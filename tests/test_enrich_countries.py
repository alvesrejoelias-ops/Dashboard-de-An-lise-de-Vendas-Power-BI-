import pandas as pd
import pytest

from scripts.enrich_countries import build_country_dimension, enrich_sales, normalize_name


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
    dimension = build_country_dimension(api_countries(), ["United Kingdom", "EIRE", "Channel Islands"])
    ireland = dimension.loc[dimension["Country"] == "EIRE"].iloc[0]
    unknown = dimension.loc[dimension["Country"] == "Channel Islands"].iloc[0]
    assert ireland["CountryISO3"] == "IRL"
    assert bool(ireland["CountryDataMatched"])
    assert not bool(unknown["CountryDataMatched"])
    assert pd.isna(unknown["Population"])


def test_enrich_sales_preserves_rows_and_adds_geography():
    sales = pd.DataFrame({"InvoiceNo": ["1", "2"], "Country": ["United Kingdom", "EIRE"]})
    enriched, dimension, report = enrich_sales(sales, api_countries())
    assert len(enriched) == 2
    assert enriched["Region"].tolist() == ["Europe", "Europe"]
    assert len(dimension) == 2
    assert report["countries_matched"] == 2


def test_enrich_sales_requires_country_column():
    with pytest.raises(ValueError, match="coluna Country"):
        enrich_sales(pd.DataFrame({"InvoiceNo": ["1"]}), api_countries())
