"""Baixa e prepara o conjunto público UCI Online Retail para o Power BI."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"
RAW_PATH = ROOT / "data/raw/Online Retail.xlsx"
OUTPUT_PATH = ROOT / "data/processed/vendas.csv"
RETURNS_PATH = ROOT / "data/processed/cancelamentos_devolucoes.csv"
REPORT_PATH = ROOT / "reports/quality_report.json"
REQUIRED = ["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"]

def download_source(destination: Path = RAW_PATH, timeout: int = 90) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size > 0:
        return destination
    request = Request(SOURCE_URL, headers={"User-Agent":"portfolio-powerbi-sales/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response, destination.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    if not destination.exists() or destination.stat().st_size == 0:
        raise RuntimeError("Download da fonte UCI retornou arquivo vazio.")
    return destination

def prepare_sales_data(raw: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame,dict]:
    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError("Colunas obrigatórias ausentes: " + ", ".join(missing))
    data = raw[REQUIRED].copy()
    received = len(data)
    data["InvoiceNo"] = data["InvoiceNo"].astype("string").str.strip()
    data["StockCode"] = data["StockCode"].astype("string").str.strip()
    data["Country"] = data["Country"].astype("string").str.strip()
    data["Description"] = data["Description"].astype("string").str.strip()
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    data["CustomerID"] = pd.to_numeric(data["CustomerID"], errors="coerce").astype("Int64")
    invalid_dates = int(data["InvoiceDate"].isna().sum())
    invalid_quantities = int(data["Quantity"].isna().sum())
    invalid_prices = int(data["UnitPrice"].isna().sum())
    data = data.dropna(subset=["InvoiceNo","InvoiceDate","Quantity","UnitPrice"])
    cancellation_mask = (
        data["InvoiceNo"].str.upper().str.startswith("C", na=False)
        | (data["Quantity"] < 0)
        | (data["UnitPrice"] <= 0)
    )
    returns = data.loc[cancellation_mask].copy()
    returns["LineAmountGBP"] = returns["Quantity"] * returns["UnitPrice"]
    sales = data.loc[~cancellation_mask & (data["Quantity"] > 0)].copy()
    sales["LineRevenueGBP"] = (sales["Quantity"] * sales["UnitPrice"]).round(2)
    sales["OrderDate"] = sales["InvoiceDate"].dt.date.astype("string")
    sales["InvoiceDate"] = sales["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    returns["InvoiceDate"] = returns["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    sales = sales.rename(columns={"InvoiceNo":"InvoiceNo","StockCode":"StockCode","Description":"Description",
        "Quantity":"Quantity","InvoiceDate":"InvoiceDate","UnitPrice":"UnitPriceGBP",
        "CustomerID":"CustomerID","Country":"Country"})
    sales = sales[["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","OrderDate",
                   "UnitPriceGBP","CustomerID","Country","LineRevenueGBP"]]
    report = {
        "source": SOURCE_URL,
        "rows_received": int(received),
        "sales_lines_output": int(len(sales)),
        "cancellation_or_non_sale_lines_separated": int(len(returns)),
        "invalid_dates_dropped": invalid_dates,
        "invalid_quantities_dropped": invalid_quantities,
        "invalid_prices_dropped": invalid_prices,
        "missing_customer_id_sales_rows_retained": int(sales["CustomerID"].isna().sum()),
        "currency": "GBP",
        "sales_rule": "Excludes invoice numbers beginning with C, non-positive quantities and non-positive unit prices.",
    }
    return sales.reset_index(drop=True), returns.reset_index(drop=True), report

def run(input_path: Path = RAW_PATH) -> dict:
    if not input_path.exists():
        download_source(input_path)
    raw = pd.read_excel(input_path, engine="openpyxl")
    sales, returns, report = prepare_sales_data(raw)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RETURNS_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sales.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
    returns.to_csv(RETURNS_PATH, index=False, encoding="utf-8-sig")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report

def main() -> int:
    parser = argparse.ArgumentParser(description="Prepara dados reais de comércio eletrônico para o Power BI.")
    parser.add_argument("--input", type=Path, default=RAW_PATH, help="Planilha UCI já baixada.")
    args = parser.parse_args()
    report = run(args.input)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Base Power BI: {OUTPUT_PATH}")
    print(f"Cancelamentos/devoluções separados: {RETURNS_PATH}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
