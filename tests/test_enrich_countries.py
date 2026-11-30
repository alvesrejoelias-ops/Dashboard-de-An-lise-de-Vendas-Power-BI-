import pandas as pd
import pytest
import requests

from scripts.enrich_countries import (
    build_country_dimension,
    enrich_sales,
    fetch_countries,
    normalize_name,
)


def api_countries():
    return [
        {
            "name": {"common": "United Kingdom"},
            "cca3": "GBR",
            "region": "Europe",
            "subregion": "Northern Europe",
            "population": 67000000,
            "capital": ["London"],
        },
        {
            "name": {"common": "Ireland"},
            "cca3": "IRL",
            "region": "Europe",
            "subregion": "Northern Europe",
            "population": 5000000,
            "capital": ["Dublin"],
        },
    ]


def test_normalize_name_ignores_accents_and_spacing():
    assert normalize_name("  Côte   d'Ivoire ") == "cote d'ivoire"


def test_country_dimension_matches_alias_and_keeps_unknown_country():
    dimension = build_country_dimension(
        api_countries(),
        ["United Kingdom", "EIRE", "Channel Islands"],
    )
    ireland = dimension.loc[dimension["Country"] == "EIRE"].iloc[0]
    unknown = dimension.loc[dimension["Country"] == "Channel Islands"].iloc[0]

    assert ireland["CountryISO3"] == "IRL"
    assert bool(ireland["CountryDataMatched"])
    assert not bool(unknown["CountryDataMatched"])
    assert pd.isna(unknown["Population"])


def test_country_dimension_ignores_malformed_api_entries():
    countries = [None, {"name": None}, {"name": {"common": "Ireland"}, "cca3": "IRL"}]

    dimension = build_country_dimension(countries, ["Ireland"])

    assert len(dimension) == 1
    assert dimension.loc[0, "CountryISO3"] == "IRL"


def test_enrich_sales_preserves_rows_and_adds_geography():
    sales = pd.DataFrame(
        {"InvoiceNo": ["1", "2"], "Country": ["United Kingdom", "EIRE"]}
    )

    enriched, dimension, report = enrich_sales(sales, api_countries())

    assert len(enriched) == 2
    assert enriched["Region"].tolist() == ["Europe", "Europe"]
    assert len(dimension) == 2
    assert report["countries_matched"] == 2


def test_enrich_sales_preserves_missing_and_unknown_countries():
    sales = pd.DataFrame(
        {
            "InvoiceNo": ["1", "2", "3"],
            "Country": ["United Kingdom", None, "Unknown Place"],
        }
    )

    enriched, dimension, report = enrich_sales(sales, api_countries())

    assert len(enriched) == 3
    assert enriched["CountryDataMatched"].tolist() == [True, False, False]
    assert report["sales_rows_without_country"] == 1
    assert report["sales_rows_with_unmatched_country"] == 1
    assert report["unmatched_country_names"] == ["Unknown Place"]
    assert len(dimension) == 2


def test_enrich_sales_requires_country_column():
    with pytest.raises(ValueError, match="coluna Country"):
        enrich_sales(pd.DataFrame({"InvoiceNo": ["1"]}), api_countries())


def test_fetch_countries_rejects_non_list_payload(monkeypatch):
    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"message": "unexpected response"}

    monkeypatch.setattr(
        "scripts.enrich_countries.requests.get",
        lambda *args, **kwargs: Response(),
    )
    monkeypatch.setattr("scripts.enrich_countries.time.sleep", lambda _: None)

    with pytest.raises(RuntimeError, match="não é uma lista JSON"):
        fetch_countries(attempts=1)


def test_fetch_countries_skips_malformed_entries(monkeypatch):
    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return [None, {"name": None}, api_countries()[0]]

    monkeypatch.setattr(
        "scripts.enrich_countries.requests.get",
        lambda *args, **kwargs: Response(),
    )

    result = fetch_countries(attempts=1)

    assert len(result) == 1
    assert result[0]["cca3"] == "GBR"


def test_fetch_countries_validates_retry_arguments():
    with pytest.raises(ValueError, match="timeout"):
        fetch_countries(timeout=0)

    with pytest.raises(ValueError, match="attempts"):
        fetch_countries(attempts=0)
