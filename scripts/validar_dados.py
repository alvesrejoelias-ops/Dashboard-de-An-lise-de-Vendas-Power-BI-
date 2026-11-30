#!/usr/bin/env python3
"""Valida estrutura e regras básicas da base didática de vendas."""

import csv
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "vendas.csv"
EXPECTED = {
    "SaleID", "OrderDate", "CustomerID", "Region", "State", "Channel",
    "Product", "Category", "Quantity", "UnitPrice", "UnitCost", "DiscountPct"
}


def main() -> int:
    errors = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        headers = set(reader.fieldnames or [])
        if headers != EXPECTED:
            errors.append(f"Colunas inesperadas. Recebidas: {sorted(headers)}")
        rows = list(reader)

    if not rows:
        errors.append("A base não possui registros.")

    seen_ids = set()
    for line, row in enumerate(rows, start=2):
        sale_id = row.get("SaleID", "").strip()
        if not sale_id:
            errors.append(f"Linha {line}: SaleID vazio.")
        elif sale_id in seen_ids:
            errors.append(f"Linha {line}: SaleID duplicado ({sale_id}).")
        seen_ids.add(sale_id)

        try:
            date.fromisoformat(row["OrderDate"])
            quantity = int(row["Quantity"])
            price = float(row["UnitPrice"])
            cost = float(row["UnitCost"])
            discount = float(row["DiscountPct"])
            if quantity <= 0:
                errors.append(f"Linha {line}: Quantity deve ser maior que zero.")
            if price <= 0 or cost < 0:
                errors.append(f"Linha {line}: preço/custo inválido.")
            if not 0 <= discount <= 1:
                errors.append(f"Linha {line}: DiscountPct deve estar entre 0 e 1.")
        except (KeyError, ValueError) as exc:
            errors.append(f"Linha {line}: valor inválido ({exc}).")

    if errors:
        print("FALHA NA VALIDACAO")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"OK: {len(rows)} registros validados; {len(seen_ids)} IDs únicos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
