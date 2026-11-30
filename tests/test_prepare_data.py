import pandas as pd
import pytest
from scripts.prepare_data import prepare_sales_data

def sample():
    return pd.DataFrame([
        {"InvoiceNo":"10001","StockCode":"A1","Description":"Item A","Quantity":2,"InvoiceDate":"2011-01-01 10:00:00","UnitPrice":5.0,"CustomerID":1,"Country":"United Kingdom"},
        {"InvoiceNo":"C10002","StockCode":"A1","Description":"Item A","Quantity":-1,"InvoiceDate":"2011-01-02 10:00:00","UnitPrice":5.0,"CustomerID":1,"Country":"United Kingdom"},
        {"InvoiceNo":"10003","StockCode":"B2","Description":"Item B","Quantity":1,"InvoiceDate":"2011-01-03 10:00:00","UnitPrice":0.0,"CustomerID":None,"Country":"France"},
    ])

def test_sales_and_returns_are_separated_and_revenue_is_calculated():
    sales, returns, report = prepare_sales_data(sample())
    assert len(sales) == 1
    assert len(returns) == 2
    assert sales.loc[0,"LineRevenueGBP"] == 10.0
    assert report["rows_received"] == 3

def test_missing_required_columns_fail():
    with pytest.raises(ValueError, match="Colunas obrigatórias"):
        prepare_sales_data(pd.DataFrame({"InvoiceNo":["1"]}))

def test_missing_customer_id_is_retained_for_sales():
    raw=sample().iloc[[0]].copy()
    raw["CustomerID"]=None
    sales, _, report=prepare_sales_data(raw)
    assert len(sales)==1
    assert pd.isna(sales.loc[0,"CustomerID"])
    assert report["missing_customer_id_sales_rows_retained"]==1
