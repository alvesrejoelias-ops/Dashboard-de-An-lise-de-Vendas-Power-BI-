"""Enriquece os países da base UCI usando a REST Countries API v3.1."""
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
API_URL = "https://restcountries.com/v3.1/all"
SALES_PATH = ROOT / "data/processed/vendas.csv"
OUTPUT_PATH = ROOT / "data/processed/vendas_enriquecidas.csv"
DIMENSION_PATH = ROOT / "data/processed/dimensao_paises.csv"
REPORT_PATH = ROOT / "reports/country_enrichment_report.json"
FIELDS = "name,cca3,region,subregion,population,capital"
ALIASES = {
    "eire": "ireland",
    "usa": "united states",
    "rsa": "south africa",
    "czech republic": "czechia",
}


def normalize_name(value: object) -> str:
    """Normaliza nomes para comparação, sem alterar o valor exibido."""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return " ".join(text.casefold().strip().split())


def fetch_countries(timeout: int = 30, attempts: int = 3) -> list[dict]:
    """Consulta a API pública; não exige chave de acesso."""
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
                raise ValueError("A resposta da REST Countries não é uma lista JSON.")
            return payload
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < attempts - 1:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Não foi possível consultar a REST Countries API: {last_error}") from last_error


def build_country_dimension(countries: list[dict], sales_countries: list[str]) -> pd.DataFrame:
    """Gera uma dimensão com uma linha por país presente nas vendas."""
    lookup: dict[str, dict] = {}
    for country in countries:
        name = country.get("name", {}).get("common")
        if name:
            lookup[normalize_name(name)] = country

    rows = []
    for country_name in sorted(set(sales_countries), key=str.casefold):
        normalized = normalize_name(country_name)
        match_name = ALIASES.get(normalized, normalized)
        country = lookup.get(match_name, {})
        capital = country.get("capital") or []
        rows.append({
            "Country": country_name,
            "CountryISO3": country.get("cca3"),
            "Region": country.get("region"),
            "Subregion": country.get("subregion"),
            "Population": country.get("population"),
            "Capital": capital[0] if capital else None,
            "CountryDataMatched": bool(country),
        })

    dimension = pd.DataFrame(rows)
    if not dimension.empty:
        dimension["Population"] = pd.to_numeric(dimension["Population"], errors="coerce").astype("Int64")
    return dimension


def enrich_sales(sales: pd.DataFrame, countries: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if "Country" not in sales.columns:
        raise ValueError("A tabela de vendas precisa conter a coluna Country.")
    dimension = build_country_dimension(countries, sales["Country"].dropna().astype(str).tolist())
    enriched = sales.merge(dimension, on="Country", how="left", validate="many_to_one")
    report = {
        "api": API_URL,
        "api_version": "v3.1",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "sales_rows": int(len(enriched)),
        "distinct_sales_countries": int(dimension["Country"].nunique()) if not dimension.empty else 0,
        "countries_matched": int(dimension["CountryDataMatched"].sum()) if not dimension.empty else 0,
        "countries_unmatched": int((~dimension["CountryDataMatched"]).sum()) if not dimension.empty else 0,
        "unmatched_country_names": dimension.loc[~dimension["CountryDataMatched"], "Country"].tolist() if not dimension.empty else [],
        "population_note": "Population is the latest value returned by the API, not a historical estimate for the 2010–2011 transaction period.",
    }
    return enriched, dimension, report


def run(input_path: Path = SALES_PATH) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"Arquivo de vendas não encontrado: {input_path}. Execute primeiro scripts/prepare_data.py.")
    sales = pd.read_csv(input_path, encoding="utf-8-sig")
    countries = fetch_countries()
    enriched, dimension, report = enrich_sales(sales, countries)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    enriched.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
    dimension.to_csv(DIMENSION_PATH, index=False, encoding="utf-8-sig")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Enriquece as vendas com dados geográficos da REST Countries API.")
    parser.add_argument("--input", type=Path, default=SALES_PATH, help="CSV produzido por prepare_data.py.")
    args = parser.parse_args()
    report = run(args.input)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Vendas enriquecidas: {OUTPUT_PATH}")
    print(f"Dimensão de países: {DIMENSION_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
