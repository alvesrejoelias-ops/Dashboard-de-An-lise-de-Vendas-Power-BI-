"""Testes estruturais do projeto Power BI versionado como PBIP."""
from scripts.validar_projeto_powerbi import validate_project


def test_projeto_pbip_com_quatro_paginas_e_visuais_validos():
    result = validate_project()
    assert result["pages"] == 4
    assert result["visuals"] >= 20
    assert result["tables"] == 4
    assert result["measures"] >= 10
