"""Baixa, valida e prepara o conjunto UCI Online Retail para o Power BI."""
from __future__ import annotations

import argparse
import json
import math
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"
RAW_PATH = ROOT / "data/raw/Online Retail.xlsx"
OUTPUT_PATH = ROOT / "data/processed/vendas.csv"
RETURNS_PATH = ROOT / "data/processed/cancelamentos_devolucoes.csv"
REPORT_PATH = ROOT / "reports/quality_report.json"

REQUIRED = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def _is_finite(value: object) -> bool:
    """Retorna False para nulos, infinitos e valores não numéricos."""
    if pd.isna(value):
        return False
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def download_source(destination: Path = RAW_PATH, timeout: int = 90) -> Path:
    """Baixa o XLSX para um temporário e só publica o arquivo após validá-lo."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size > 0:
        if zipfile.is_zipfile(destination):
            return destination
        destination.unlink()

    temporary_path = destination.with_name(destination.name + ".part")
    request = Request(
        SOURCE_URL,
        headers={"User-Agent": "portfolio-powerbi-sales/1.0"},
    )
    try:
        with urlopen(request, timeout=timeout) as response, temporary_path.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)

        if not zipfile.is_zipfile(temporary_path):
            raise RuntimeError("O download da fonte UCI não produziu um arquivo XLSX válido.")

        temporary_path.replace(destination)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise

    return destination


def prepare_sales_data(
    raw: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Valida os campos essenciais, separa não-vendas e calcula receita bruta."""
    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError("Colunas obrigatórias ausentes: " + ", ".join(missing))

    data = raw[REQUIRED].copy()
    rows_received = len(data)

    for column in ("InvoiceNo", "StockCode", "Description", "Country"):
        data[column] = data[column].astype("string").str.strip()

    # País ausente é preservado como nulo: a venda continua válida, mas sem geografia.
    data["Country"] = data["Country"].replace("", pd.NA)
    data["StockCode"] = data["StockCode"].replace("", pd.NA)
    data["InvoiceNo"] = data["InvoiceNo"].replace("", pd.NA)

    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    customer_ids = pd.to_numeric(data["CustomerID"], errors="coerce")

    invalid_customer_ids = customer_ids.notna() & (customer_ids % 1 != 0)
    customer_ids = customer_ids.mask(invalid_customer_ids)
    data["CustomerID"] = customer_ids.astype("Int64")

    invalid_dates = int(data["InvoiceDate"].isna().sum())
    invalid_quantities = int(
        (~data["Quantity"].map(_is_finite)).sum()
        + (
            data["Quantity"].map(_is_finite)
            & data["Quantity"].notna()
            & (data["Quantity"] % 1 != 0)
        ).sum()
    )
    invalid_prices = int((~data["UnitPrice"].map(_is_finite)).sum())

    # Quantidade é inteira no conjunto de origem; valores fracionários não são aceitos.
    finite_quantity = data["Quantity"].map(_is_finite)
    integer_quantity = finite_quantity & (data["Quantity"] % 1 == 0)
    finite_price = data["UnitPrice"].map(_is_finite)
    valid_required = (
        data["InvoiceNo"].notna()
        & data["StockCode"].notna()
        & data["InvoiceDate"].notna()
        & integer_quantity
        & finite_price
    )
    rows_dropped_invalid = int((~valid_required).sum())
    data = data.loc[valid_required].copy()
    data["Quantity"] = data["Quantity"].astype("int64")

    if data.empty:
        raise ValueError("Nenhuma linha válida permaneceu após a validação da base.")

    cancellation_invoice = data["InvoiceNo"].str.upper().str.startswith("C", na=False)
    non_positive_quantity = data["Quantity"] <= 0
    non_positive_price = data["UnitPrice"] <= 0
    non_sale_mask = cancellation_invoice | non_positive_quantity | non_positive_price

    returns = data.loc[non_sale_mask].copy()
    returns["LineAmountGBP"] = (
        returns["Quantity"] * returns["UnitPrice"]
    ).round(2)
    returns["OrderDate"] = returns["InvoiceDate"].dt.date.astype("string")
    returns["InvoiceDate"] = returns["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    returns = returns.rename(columns={"UnitPrice": "UnitPriceGBP"})

    sales = data.loc[~non_sale_mask].copy()
    sales["LineRevenueGBP"] = (
        sales["Quantity"] * sales["UnitPrice"]
    ).round(2)
    sales["OrderDate"] = sales["InvoiceDate"].dt.date.astype("string")
    sales["InvoiceDate"] = sales["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    sales = sales.rename(columns={"UnitPrice": "UnitPriceGBP"})
    sales = sales[
        [
            "InvoiceNo",
            "StockCode",
            "Description",
            "Quantity",
            "InvoiceDate",
            "OrderDate",
            "UnitPriceGBP",
            "CustomerID",
            "Country",
            "LineRevenueGBP",
        ]
    ]

    if sales.empty:
        raise ValueError("A validação não encontrou nenhuma linha de venda positiva.")

    report = {
        "source": SOURCE_URL,
        "rows_received": int(rows_received),
        "sales_lines_output": int(len(sales)),
        "cancellation_or_non_sale_lines_separated": int(len(returns)),
        "rows_dropped_invalid_required_fields": rows_dropped_invalid,
        "invalid_dates": invalid_dates,
        "invalid_or_fractional_quantities": invalid_quantities,
        "invalid_or_non_finite_prices": invalid_prices,
        "non_integer_customer_ids_set_to_missing": int(invalid_customer_ids.sum()),
        "sales_rows_without_country_retained": int(sales["Country"].isna().sum()),
        "missing_customer_id_sales_rows_retained": int(sales["CustomerID"].isna().sum()),
        "cancellation_invoice_lines_separated": int(cancellation_invoice.sum()),
        "non_positive_quantity_lines_separated": int(non_positive_quantity.sum()),
        "non_positive_price_lines_separated": int(non_positive_price.sum()),
        "duplicate_sales_rows_not_removed": int(sales.duplicated().sum()),
        "period_start": sales["OrderDate"].min(),
        "period_end": sales["OrderDate"].max(),
        "currency": "GBP",
        "sales_rule": (
            "Excludes invoice numbers beginning with C, non-positive quantities "
            "and non-positive unit prices. Missing country/customer IDs are retained."
        ),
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
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prepara dados reais de comércio eletrônico para o Power BI."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=RAW_PATH,
        help="Planilha UCI já baixada.",
    )
    args = parser.parse_args()

    report = run(args.input)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Base Power BI: {OUTPUT_PATH}")
    print(f"Cancelamentos/devoluções separados: {RETURNS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
