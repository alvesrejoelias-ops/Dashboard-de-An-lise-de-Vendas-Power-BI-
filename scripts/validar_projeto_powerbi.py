"""Valida a estrutura PBIP/PBIR/TMDL e os campos usados pelos visuais."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POWERBI_ROOT = ROOT / "powerbi"
REPORT_ROOT = POWERBI_ROOT / "DashboardVendas.Report"
MODEL_ROOT = POWERBI_ROOT / "DashboardVendas.SemanticModel"
EXPECTED_PAGES = ["Executiva", "Produtos", "Geografia", "Temporal"]


def _load_json(path: Path):
    if not path.is_file():
        raise FileNotFoundError(f"Arquivo obrigatório ausente: {path.relative_to(ROOT)}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido em {path.relative_to(ROOT)}: {exc}") from exc


def _model_catalog():
    tables = set()
    columns = {}
    measures = set()
    for path in (MODEL_ROOT / "definition" / "tables").glob("*.tmdl"):
        lines = path.read_text(encoding="utf-8").splitlines()
        table_line = next((line for line in lines if line.startswith("table ")), None)
        if not table_line:
            raise ValueError(f"Tabela TMDL não identificada em {path.name}.")
        table = table_line[len("table "):].strip().strip("'")
        tables.add(table)
        columns[table] = set()
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("column "):
                columns[table].add(stripped[len("column "):].strip().strip("'"))
            elif table == "Medidas" and stripped.startswith("measure "):
                measure_name = stripped[len("measure "):].split("=", 1)[0].strip().strip("'")
                measures.add(measure_name)
    return tables, columns, measures


def validate_project():
    pbip = _load_json(POWERBI_ROOT / "DashboardVendas.pbip")
    pbir = _load_json(REPORT_ROOT / "definition.pbir")
    _load_json(REPORT_ROOT / "definition" / "report.json")
    _load_json(REPORT_ROOT / "definition" / "version.json")
    pbism = _load_json(MODEL_ROOT / "definition.pbism")
    if pbip["artifacts"][0]["report"]["path"] != "DashboardVendas.Report":
        raise ValueError("Referência PBIP para a pasta de relatório está incorreta.")
    if pbir["datasetReference"]["byPath"]["path"] != "../DashboardVendas.SemanticModel":
        raise ValueError("Referência do relatório para o modelo semântico está incorreta.")
    if pbism.get("version") != "4.2":
        raise ValueError("Versão inesperada do modelo semântico.")

    pages_meta = _load_json(REPORT_ROOT / "definition" / "pages" / "pages.json")
    page_order = pages_meta.get("pageOrder", [])
    if page_order != EXPECTED_PAGES:
        raise ValueError(f"Páginas esperadas: {EXPECTED_PAGES}; recebidas: {page_order}.")

    tables, columns, measures = _model_catalog()
    if tables != {"Vendas", "DimensaoPaises", "Calendario", "Medidas"}:
        raise ValueError(f"Tabelas inesperadas no modelo: {tables}.")
    expression_text = (MODEL_ROOT / "definition" / "expressions.tmdl").read_text(encoding="utf-8")
    if "pPastaProjeto" not in expression_text or "CAMINHO" not in expression_text:
        raise ValueError("Parâmetro pPastaProjeto ou placeholder ausente.")

    visual_count = 0
    for page_name in page_order:
        page_dir = REPORT_ROOT / "definition" / "pages" / page_name
        page = _load_json(page_dir / "page.json")
        if page.get("width") != 1280 or page.get("height") != 720:
            raise ValueError(f"Dimensão inesperada na página {page_name}.")
        visual_files = sorted((page_dir / "visuals").glob("*/visual.json"))
        if not visual_files:
            raise ValueError(f"A página {page_name} não possui visuais.")
        for visual_path in visual_files:
            visual = _load_json(visual_path)
            visual_count += 1
            if visual.get("name") != visual_path.parent.name:
                raise ValueError(f"Nome do visual divergente em {visual_path.relative_to(ROOT)}.")
            position = visual.get("position", {})
            if any(position.get(k, 0) <= 0 for k in ("width", "height")):
                raise ValueError(f"Dimensão inválida em {visual_path.relative_to(ROOT)}.")
            query_state = visual.get("visual", {}).get("query", {}).get("queryState", {})
            for role in query_state.values():
                for projection in role.get("projections", []):
                    field = projection.get("field", {})
                    if "Measure" in field:
                        ref = field["Measure"]
                        entity = ref["Expression"]["SourceRef"]["Entity"]
                        prop = ref["Property"]
                        if entity != "Medidas" or prop not in measures:
                            raise ValueError(f"Medida inexistente: {entity}.{prop}.")
                    elif "Column" in field:
                        ref = field["Column"]
                        entity = ref["Expression"]["SourceRef"]["Entity"]
                        prop = ref["Property"]
                        if entity not in tables or prop not in columns.get(entity, set()):
                            raise ValueError(f"Coluna inexistente: {entity}.{prop}.")

    if visual_count < 20:
        raise ValueError(f"Quantidade inesperada de visuais: {visual_count}.")
    relations = (MODEL_ROOT / "definition" / "relationships.tmdl").read_text(encoding="utf-8")
    expected_pairs = [
        ("fromColumn: Vendas.Country", "toColumn: DimensaoPaises.Country"),
        ("fromColumn: Vendas.OrderDate", "toColumn: Calendario.Date"),
    ]
    for source, target in expected_pairs:
        if source not in relations or target not in relations:
            raise ValueError(f"Relacionamento ausente: {source} -> {target}.")

    return {"pages": len(page_order), "visuals": visual_count, "measures": len(measures), "tables": len(tables)}


def main():
    try:
        result = validate_project()
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(f"FALHA NA VALIDACAO PBIP: {exc}", file=sys.stderr)
        return 1
    print(
        "OK: PBIP validado — "
        f"{result['pages']} páginas, {result['visuals']} visuais, "
        f"{result['measures']} medidas e {result['tables']} tabelas."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
