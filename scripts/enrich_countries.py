"""Enriquece as vendas usando o endpoint público countries.dev."""
from __future__ import annotations

import argparse
import json
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
API_URL = "https://countries.dev/countries"
FIELDS = "name,alpha3Code,region,subregion,population,capital,altSpellings"
SALES_PATH = ROOT / "data/processed/vendas.csv"
OUTPUT_PATH = ROOT / "data/processed/vendas_enriquecidas.csv"
DIMENSION_PATH = ROOT / "data/processed/dimensao_paises.csv"
REPORT_PATH = ROOT / "reports/country_enrichment_report.json"

# Nomes usados na base UCI que podem diferir do nome comum da API.
ALIASES = {
    "eire": "ireland",
    "usa": "united states of america",
    "united states": "united states of america",
    "rsa": "south africa",
    "cote d'ivoire": "ivory coast",
}

# UCI identifica o Reino Unido pelo nome; o fallback ISO evita depender
# da grafia (nome comum/oficial) fornecida pela API.
ISO3_ALIASES = {
    "united kingdom": "GBR",
}


def normalize_name(value: object) -> str:
    """Normaliza nomes para comparação, sem alterar o valor exibido."""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return " ".join(text.casefold().strip().split())


def fetch_countries(timeout: int = 30, attempts: int = 3) -> list[dict]:
    """Consulta countries.dev sem chave, com timeout, tentativas e validação."""
    if timeout <= 0:
        raise ValueError("timeout precisa ser maior que zero.")
    if attempts < 1:
        raise ValueError("attempts precisa ser pelo menos 1.")

    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            response = requests.get(
                API_URL,
                params={"fields": FIELDS},
                timeout=timeout,
                headers={"User-Agent": "portfolio-sales-dashboard/1.0"},
            )
            response.raise_for_status()
            payload = response.json()

            if not isinstance(payload, list):
                raise ValueError("A resposta de countries.dev não é uma lista JSON.")

            valid_countries = []
            for item in payload:
                if not isinstance(item, dict):
                    continue
                name = item.get("name")
                alpha3_code = item.get("alpha3Code")
                if (
                    isinstance(name, str)
                    and name.strip()
                    and isinstance(alpha3_code, str)
                    and len(alpha3_code.strip()) == 3
                ):
                    valid_countries.append(item)

            if not valid_countries:
                raise ValueError(
                    "A resposta de countries.dev não contém países em formato reconhecível."
                )

            return valid_countries
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < attempts - 1:
                time.sleep(1.5 * (attempt + 1))

    raise RuntimeError(
        f"Não foi possível consultar countries.dev: {last_error}"
    ) from last_error


def build_country_dimension(
    countries: list[dict],
    sales_countries: list[str],
) -> pd.DataFrame:
    """Gera uma dimensão com uma linha por país não vazio presente nas vendas."""
    lookup: dict[str, dict] = {}
    lookup_by_iso3: dict[str, dict] = {}
    for country in countries:
        if not isinstance(country, dict):
            continue
        common_name = country.get("name")
        alpha3_code = country.get("alpha3Code")
        if (
            isinstance(common_name, str)
            and common_name.strip()
            and isinstance(alpha3_code, str)
            and len(alpha3_code.strip()) == 3
        ):
            lookup.setdefault(normalize_name(common_name), country)
            lookup_by_iso3.setdefault(alpha3_code.strip().upper(), country)
            alternate_names = country.get("altSpellings") or []
            if isinstance(alternate_names, list):
                for alternate_name in alternate_names:
                    if isinstance(alternate_name, str) and alternate_name.strip():
                        lookup.setdefault(normalize_name(alternate_name), country)

    unique_sales_countries = {
        str(value).strip()
        for value in sales_countries
        if value is not None and str(value).strip()
    }

    rows = []
    for country_name in sorted(unique_sales_countries, key=str.casefold):
        normalized = normalize_name(country_name)
        match_name = ALIASES.get(normalized, normalized)
        country = lookup.get(match_name) or lookup.get(normalized) or {}
        if not country:
            country_iso3 = ISO3_ALIASES.get(normalized)
            if country_iso3:
                country = lookup_by_iso3.get(country_iso3, {})

        capital = country.get("capital")
        if isinstance(capital, list):
            capital = capital[0] if capital else None

        rows.append(
            {
                "Country": country_name,
                "CountryISO3": country.get("alpha3Code"),
                "Region": country.get("region"),
                "Subregion": country.get("subregion"),
                "Population": country.get("population"),
                "Capital": capital,
                "CountryDataMatched": bool(country),
            }
        )

    dimension = pd.DataFrame(
        rows,
        columns=[
            "Country",
            "CountryISO3",
            "Region",
            "Subregion",
            "Population",
            "Capital",
            "CountryDataMatched",
        ],
    )
    if not dimension.empty:
        dimension["Population"] = pd.to_numeric(
            dimension["Population"], errors="coerce"
        ).astype("Int64")

    return dimension


def enrich_sales(
    sales: pd.DataFrame,
    countries: list[dict],
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if "Country" not in sales.columns:
        raise ValueError("A tabela de vendas precisa conter a coluna Country.")

    enriched_source = sales.copy()
    enriched_source["Country"] = (
        enriched_source["Country"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    country_values = enriched_source["Country"].dropna().astype(str).tolist()
    dimension = build_country_dimension(countries, country_values)

    enriched = enriched_source.merge(
        dimension,
        on="Country",
        how="left",
        validate="many_to_one",
    )
    enriched["CountryDataMatched"] = (
        enriched["CountryDataMatched"].astype("boolean").fillna(False).astype(bool)
    )

    unmatched_countries = (
        dimension.loc[~dimension["CountryDataMatched"], "Country"].tolist()
        if not dimension.empty
        else []
    )
    report = {
        "api": API_URL,
        "api_version": "countries.dev (unversioned endpoint)",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "sales_rows": int(len(enriched)),
        "sales_rows_without_country": int(enriched["Country"].isna().sum()),
        "sales_rows_with_unmatched_country": int(
            (
                enriched["Country"].notna()
                & ~enriched["CountryDataMatched"]
            ).sum()
        ),
        "distinct_sales_countries": int(dimension["Country"].nunique()),
        "countries_matched": int(dimension["CountryDataMatched"].sum()),
        "countries_unmatched": int((~dimension["CountryDataMatched"]).sum()),
        "unmatched_country_names": unmatched_countries,
        "population_note": (
            "Population is the value supplied by countries.dev. The API response "
            "does not provide a historical reference year; do not interpret it "
            "as population during the 2010–2011 transaction period."
        ),
    }

    return enriched, dimension, report


def run(input_path: Path = SALES_PATH) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(
            f"Arquivo de vendas não encontrado: {input_path}. "
            "Execute primeiro scripts/prepare_data.py."
        )

    sales = pd.read_csv(
        input_path,
        encoding="utf-8-sig",
        dtype={"InvoiceNo": "string", "StockCode": "string"},
    )
    countries = fetch_countries()
    enriched, dimension, report = enrich_sales(sales, countries)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    enriched.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
    dimension.to_csv(DIMENSION_PATH, index=False, encoding="utf-8-sig")
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Enriquece vendas com dados geográficos do countries.dev."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=SALES_PATH,
        help="CSV produzido por prepare_data.py.",
    )
    args = parser.parse_args()

    report = run(args.input)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Vendas enriquecidas: {OUTPUT_PATH}")
    print(f"Dimensão de países: {DIMENSION_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
