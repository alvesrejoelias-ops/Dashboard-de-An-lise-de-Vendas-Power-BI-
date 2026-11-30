#!/usr/bin/env python3
"""Valida os CSVs gerados pelo pipeline real UCI Online Retail."""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SALES_PATH = ROOT / "data" / "processed" / "vendas.csv"
ENRICHED_PATH = ROOT / "data" / "processed" / "vendas_enriquecidas.csv"
COUNTRIES_PATH = ROOT / "data" / "processed" / "dimensao_paises.csv"

SALES_COLUMNS = [
    "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
    "OrderDate", "UnitPriceGBP", "CustomerID", "Country", "LineRevenueGBP",
]
GEOGRAPHY_COLUMNS = [
    "CountryISO3", "Region", "Subregion", "Population", "Capital",
    "CountryDataMatched",
]
COUNTRY_COLUMNS = [
    "Country", "CountryISO3", "Region", "Subregion", "Population",
    "Capital", "CountryDataMatched",
]
CRITICAL_COUNTRY_CODES = {
    "United Kingdom": "GBR",
}


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError(f"CSV sem cabeçalho: {path}")
        return list(reader.fieldnames), list(reader)


def _decimal(value: str, field: str, line: int, errors: list[str]) -> Decimal | None:
    try:
        result = Decimal(value)
        if not result.is_finite():
            raise InvalidOperation
        return result
    except (InvalidOperation, TypeError, ValueError):
        errors.append(f"Linha {line}: {field} precisa ser um número finito.")
        return None


def validate_sales_file(path: Path = SALES_PATH) -> int:
    """Confere esquema, tipos, regras de venda e cálculo de receita."""
    headers, rows = _read_csv(path)
    errors: list[str] = []

    if headers != SALES_COLUMNS:
        errors.append(
            "Cabeçalho inesperado. "
            f"Esperado: {SALES_COLUMNS}. Recebido: {headers}."
        )
    if not rows:
        errors.append("A base de vendas não possui registros.")

    for line, row in enumerate(rows, start=2):
        invoice = (row.get("InvoiceNo") or "").strip()
        stock_code = (row.get("StockCode") or "").strip()

        if not invoice:
            errors.append(f"Linha {line}: InvoiceNo vazio.")
        elif invoice.upper().startswith("C"):
            errors.append(f"Linha {line}: fatura de cancelamento na tabela de vendas.")
        if not stock_code:
            errors.append(f"Linha {line}: StockCode vazio.")

        try:
            quantity = int(row.get("Quantity", ""))
            if quantity <= 0:
                errors.append(f"Linha {line}: Quantity deve ser maior que zero.")
        except (TypeError, ValueError):
            quantity = None
            errors.append(f"Linha {line}: Quantity precisa ser um inteiro.")

        price = _decimal(row.get("UnitPriceGBP", ""), "UnitPriceGBP", line, errors)
        revenue = _decimal(row.get("LineRevenueGBP", ""), "LineRevenueGBP", line, errors)

        if price is not None and price <= 0:
            errors.append(f"Linha {line}: UnitPriceGBP deve ser maior que zero.")
        if revenue is not None and revenue < 0:
            errors.append(f"Linha {line}: LineRevenueGBP não pode ser negativa.")
        if quantity is not None and price is not None and revenue is not None:
            expected_revenue = Decimal(quantity) * price
            rounded_expected_revenue = expected_revenue.quantize(Decimal("0.01"))
            if revenue != rounded_expected_revenue:
                errors.append(
                    f"Linha {line}: LineRevenueGBP não corresponde a "
                    "Quantity × UnitPriceGBP."
                )

        try:
            invoice_date = datetime.fromisoformat(row.get("InvoiceDate", ""))
        except (TypeError, ValueError):
            invoice_date = None
            errors.append(f"Linha {line}: InvoiceDate inválida.")

        try:
            order_date = date.fromisoformat(row.get("OrderDate", ""))
            if invoice_date is not None and order_date != invoice_date.date():
                errors.append(
                    f"Linha {line}: OrderDate diverge da data de InvoiceDate."
                )
        except (TypeError, ValueError):
            errors.append(f"Linha {line}: OrderDate inválida.")

        customer_id = (row.get("CustomerID") or "").strip()
        if customer_id:
            try:
                parsed_customer_id = Decimal(customer_id)
                if (
                    not parsed_customer_id.is_finite()
                    or parsed_customer_id != parsed_customer_id.to_integral_value()
                ):
                    raise InvalidOperation
            except (InvalidOperation, ValueError):
                errors.append(f"Linha {line}: CustomerID deve ser inteiro ou vazio.")

    if errors:
        raise ValueError("\n".join(errors))
    return len(rows)


def validate_enriched_files(
    sales_row_count: int,
    enriched_path: Path = ENRICHED_PATH,
    countries_path: Path = COUNTRIES_PATH,
) -> tuple[int, int]:
    """Confere preservação das linhas e integridade básica da dimensão geográfica."""
    enriched_headers, enriched_rows = _read_csv(enriched_path)
    country_headers, country_rows = _read_csv(countries_path)
    errors: list[str] = []

    expected_enriched = SALES_COLUMNS + GEOGRAPHY_COLUMNS
    if enriched_headers != expected_enriched:
        errors.append(
            "Cabeçalho inesperado em vendas_enriquecidas.csv. "
            f"Esperado: {expected_enriched}. Recebido: {enriched_headers}."
        )
    if country_headers != COUNTRY_COLUMNS:
        errors.append(
            "Cabeçalho inesperado em dimensao_paises.csv. "
            f"Esperado: {COUNTRY_COLUMNS}. Recebido: {country_headers}."
        )
    if len(enriched_rows) != sales_row_count:
        errors.append(
            "O enriquecimento alterou a quantidade de linhas: "
            f"{sales_row_count} vendas e {len(enriched_rows)} enriquecidas."
        )

    dimension_by_country: dict[str, dict[str, str]] = {}
    for line, row in enumerate(country_rows, start=2):
        country = (row.get("Country") or "").strip()
        if not country:
            errors.append(f"Dimensão linha {line}: Country vazio.")
        elif country in dimension_by_country:
            errors.append(f"Dimensão linha {line}: país duplicado ({country}).")
        else:
            dimension_by_country[country] = row

        matched = (row.get("CountryDataMatched") or "").strip().lower()
        if matched not in {"true", "false"}:
            errors.append(f"Dimensão linha {line}: CountryDataMatched inválido.")
        if matched == "true":
            iso3 = (row.get("CountryISO3") or "").strip()
            if len(iso3) != 3 or not iso3.isalpha():
                errors.append(f"Dimensão linha {line}: CountryISO3 inválido.")

    for line, row in enumerate(enriched_rows, start=2):
        country = (row.get("Country") or "").strip()
        matched = (row.get("CountryDataMatched") or "").strip().lower()

        if matched not in {"true", "false"}:
            errors.append(f"Vendas enriquecidas linha {line}: CountryDataMatched inválido.")
            continue
        if not country and matched == "true":
            errors.append(
                f"Vendas enriquecidas linha {line}: país vazio marcado como correspondente."
            )
        if country and country not in dimension_by_country:
            errors.append(
                f"Vendas enriquecidas linha {line}: país ausente da dimensão ({country})."
            )
        if country and country in dimension_by_country:
            dimension_match = (
                dimension_by_country[country].get("CountryDataMatched", "").strip().lower()
            )
            if matched != dimension_match:
                errors.append(
                    f"Vendas enriquecidas linha {line}: status de correspondência "
                    "diverge da dimensão de países."
                )
        if matched == "true":
            iso3 = (row.get("CountryISO3") or "").strip()
            if len(iso3) != 3 or not iso3.isalpha():
                errors.append(
                    f"Vendas enriquecidas linha {line}: CountryISO3 inválido."
                )

    # O mercado principal da base UCI é o Reino Unido. Não permita que o
    # pipeline passe com uma falha silenciosa justamente nesse relacionamento.
    for critical_country, expected_iso3 in CRITICAL_COUNTRY_CODES.items():
        critical_row = dimension_by_country.get(critical_country)
        if critical_row is None:
            errors.append(
                f"País essencial ausente da dimensão: {critical_country}."
            )
            continue
        critical_match = (
            critical_row.get("CountryDataMatched", "").strip().lower()
        )
        critical_iso3 = critical_row.get("CountryISO3", "").strip().upper()
        if critical_match != "true" or critical_iso3 != expected_iso3:
            errors.append(
                f"{critical_country} precisa estar associado a {expected_iso3}; "
                f"recebido CountryDataMatched={critical_match!r}, "
                f"CountryISO3={critical_iso3!r}."
            )

    sales_countries = {
        (row.get("Country") or "").strip()
        for row in enriched_rows
        if (row.get("Country") or "").strip()
    }
    if sales_countries != set(dimension_by_country):
        errors.append(
            "A dimensão não contém exatamente os países não vazios presentes nas vendas."
        )

    if errors:
        raise ValueError("\n".join(errors))
    return len(enriched_rows), len(country_rows)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Valida a base real preparada e, opcionalmente, o enriquecimento geográfico."
    )
    parser.add_argument(
        "--enriched",
        action="store_true",
        help="Valida também vendas_enriquecidas.csv e dimensao_paises.csv.",
    )
    args = parser.parse_args()

    try:
        sales_count = validate_sales_file()
        print(f"OK: {sales_count} linhas de venda validadas.")
        if args.enriched:
            enriched_count, country_count = validate_enriched_files(sales_count)
            print(
                f"OK: {enriched_count} linhas enriquecidas e "
                f"{country_count} países na dimensão."
            )
    except (FileNotFoundError, ValueError) as exc:
        print(f"FALHA NA VALIDAÇÃO: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
