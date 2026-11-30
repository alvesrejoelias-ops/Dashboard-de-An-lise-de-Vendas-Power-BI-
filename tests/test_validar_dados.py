import csv

import pytest

from scripts.validar_dados import (
    SALES_COLUMNS,
    COUNTRY_COLUMNS,
    GEOGRAPHY_COLUMNS,
    validate_enriched_files,
    validate_sales_file,
)


def write_csv(path, headers, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def valid_sale():
    return {
        "InvoiceNo": "536365",
        "StockCode": "85123A",
        "Description": "WHITE HANGING HEART T-LIGHT HOLDER",
        "Quantity": "6",
        "InvoiceDate": "2010-12-01 08:26:00",
        "OrderDate": "2010-12-01",
        "UnitPriceGBP": "2.55",
        "CustomerID": "17850",
        "Country": "United Kingdom",
        "LineRevenueGBP": "15.30",
    }


def valid_country():
    return {
        "Country": "United Kingdom",
        "CountryISO3": "GBR",
        "Region": "Europe",
        "Subregion": "Northern Europe",
        "Population": "67000000",
        "Capital": "London",
        "CountryDataMatched": "True",
    }


def test_validate_sales_file_accepts_valid_real_schema(tmp_path):
    path = tmp_path / "vendas.csv"
    write_csv(path, SALES_COLUMNS, [valid_sale()])
    assert validate_sales_file(path) == 1


def test_validate_sales_file_rejects_cancelled_invoice(tmp_path):
    path = tmp_path / "vendas.csv"
    row = valid_sale()
    row["InvoiceNo"] = "C536365"
    write_csv(path, SALES_COLUMNS, [row])

    with pytest.raises(ValueError, match="cancelamento"):
        validate_sales_file(path)


def test_validate_sales_file_rejects_inconsistent_revenue(tmp_path):
    path = tmp_path / "vendas.csv"
    row = valid_sale()
    row["LineRevenueGBP"] = "10.00"
    write_csv(path, SALES_COLUMNS, [row])

    with pytest.raises(ValueError, match="não corresponde"):
        validate_sales_file(path)


def test_validate_sales_file_rejects_one_cent_revenue_difference(tmp_path):
    path = tmp_path / "vendas.csv"
    row = valid_sale()
    row["LineRevenueGBP"] = "15.29"
    write_csv(path, SALES_COLUMNS, [row])

    with pytest.raises(ValueError, match="não corresponde"):
        validate_sales_file(path)


def test_validate_sales_file_accepts_missing_customer_and_country(tmp_path):
    path = tmp_path / "vendas.csv"
    row = valid_sale()
    row["CustomerID"] = ""
    row["Country"] = ""
    write_csv(path, SALES_COLUMNS, [row])
    assert validate_sales_file(path) == 1


def test_validate_enriched_files_checks_row_count_and_dimension(tmp_path):
    enriched_path = tmp_path / "vendas_enriquecidas.csv"
    countries_path = tmp_path / "dimensao_paises.csv"
    country = valid_country()
    enriched = {**valid_sale(), **country}

    write_csv(enriched_path, SALES_COLUMNS + GEOGRAPHY_COLUMNS, [enriched])
    write_csv(countries_path, COUNTRY_COLUMNS, [country])

    assert validate_enriched_files(
        1, enriched_path=enriched_path, countries_path=countries_path
    ) == (1, 1)


def test_validate_enriched_files_rejects_duplicate_dimension_country(tmp_path):
    enriched_path = tmp_path / "vendas_enriquecidas.csv"
    countries_path = tmp_path / "dimensao_paises.csv"
    country = valid_country()
    enriched = {**valid_sale(), **country}

    write_csv(enriched_path, SALES_COLUMNS + GEOGRAPHY_COLUMNS, [enriched])
    write_csv(countries_path, COUNTRY_COLUMNS, [country, country])

    with pytest.raises(ValueError, match="país duplicado"):
        validate_enriched_files(
            1, enriched_path=enriched_path, countries_path=countries_path
        )


def test_validate_sales_file_accepts_positive_sub_cent_price_rounded_to_zero(tmp_path):
    path = tmp_path / "vendas.csv"
    row = valid_sale()
    row["Quantity"] = "1"
    row["UnitPriceGBP"] = "0.001"
    row["LineRevenueGBP"] = "0.00"
    write_csv(path, SALES_COLUMNS, [row])

    assert validate_sales_file(path) == 1


def test_validate_enriched_files_requires_united_kingdom_iso3_match(tmp_path):
    enriched_path = tmp_path / "vendas_enriquecidas.csv"
    countries_path = tmp_path / "dimensao_paises.csv"
    country = valid_country()
    country["CountryISO3"] = ""
    country["CountryDataMatched"] = "False"
    enriched = {**valid_sale(), **country}

    write_csv(enriched_path, SALES_COLUMNS + GEOGRAPHY_COLUMNS, [enriched])
    write_csv(countries_path, COUNTRY_COLUMNS, [country])

    with pytest.raises(ValueError, match="United Kingdom precisa estar associado a GBR"):
        validate_enriched_files(
            1, enriched_path=enriched_path, countries_path=countries_path
        )
