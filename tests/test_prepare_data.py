import pandas as pd
import pytest

from scripts.prepare_data import prepare_sales_data


def sample():
    return pd.DataFrame(
        [
            {
                "InvoiceNo": "10001",
                "StockCode": "A1",
                "Description": "Item A",
                "Quantity": 2,
                "InvoiceDate": "2011-01-01 10:00:00",
                "UnitPrice": 5.0,
                "CustomerID": 1,
                "Country": "United Kingdom",
            },
            {
                "InvoiceNo": "C10002",
                "StockCode": "A1",
                "Description": "Item A",
                "Quantity": -1,
                "InvoiceDate": "2011-01-02 10:00:00",
                "UnitPrice": 5.0,
                "CustomerID": 1,
                "Country": "United Kingdom",
            },
            {
                "InvoiceNo": "10003",
                "StockCode": "B2",
                "Description": "Item B",
                "Quantity": 1,
                "InvoiceDate": "2011-01-03 10:00:00",
                "UnitPrice": 0.0,
                "CustomerID": None,
                "Country": "France",
            },
        ]
    )


def test_sales_and_returns_are_separated_and_revenue_is_calculated():
    sales, returns, report = prepare_sales_data(sample())

    assert len(sales) == 1
    assert len(returns) == 2
    assert sales.loc[0, "LineRevenueGBP"] == 10.0
    assert report["rows_received"] == 3
    assert report["sales_lines_output"] == 1
    assert report["cancellation_or_non_sale_lines_separated"] == 2


def test_missing_required_columns_fail():
    with pytest.raises(ValueError, match="Colunas obrigatórias"):
        prepare_sales_data(pd.DataFrame({"InvoiceNo": ["1"]}))


def test_missing_customer_id_is_retained_for_sales():
    raw = sample().iloc[[0]].copy()
    raw["CustomerID"] = None

    sales, _, report = prepare_sales_data(raw)

    assert len(sales) == 1
    assert pd.isna(sales.loc[0, "CustomerID"])
    assert report["missing_customer_id_sales_rows_retained"] == 1


def test_missing_country_is_retained_for_sales():
    raw = sample().iloc[[0]].copy()
    raw["Country"] = "  "

    sales, _, report = prepare_sales_data(raw)

    assert len(sales) == 1
    assert pd.isna(sales.loc[0, "Country"])
    assert report["sales_rows_without_country_retained"] == 1


def test_blank_invoice_number_and_stock_code_are_dropped():
    raw = sample().iloc[[0]].copy()
    raw.loc[raw.index[0], "InvoiceNo"] = " "
    raw.loc[raw.index[0], "StockCode"] = "A1"

    with pytest.raises(ValueError, match="Nenhuma linha válida"):
        prepare_sales_data(raw)


def test_non_finite_prices_are_dropped_instead_of_creating_infinite_revenue():
    raw = sample().iloc[[0]].copy()
    raw.loc[raw.index[0], "UnitPrice"] = float("inf")

    with pytest.raises(ValueError, match="Nenhuma linha válida"):
        prepare_sales_data(raw)


def test_fractional_customer_id_is_set_to_missing_without_dropping_sale():
    raw = sample().iloc[[0]].copy()
    raw.loc[raw.index[0], "CustomerID"] = 123.5

    sales, _, report = prepare_sales_data(raw)

    assert len(sales) == 1
    assert pd.isna(sales.loc[0, "CustomerID"])
    assert report["non_integer_customer_ids_set_to_missing"] == 1
