"""Checks on the committed files: run these after every data refresh."""

import pandas as pd
import pytest

import build_map
import check_robustness
from decisions import (
    DATA_DOWNLOADED,
    EUROSTAT_DISCONTINUED,
    OECD_EXTENSION,
    OECD_OWN_SURVEY,
    OECD_SURVEY_NOT_CHECKED,
    PROJECT_FLAGS,
)
from sources import PROCESSED_DIR, PROJECT_ROOT

HEADLINE = "layer_median_mean_ratio.csv"
SNAPSHOT = "snapshot_median_mean_ratio.csv"


def read(filename):
    return pd.read_csv(PROCESSED_DIR / filename, keep_default_na=False)


def test_each_country_has_one_source():
    assert (read(HEADLINE).groupby("country")["source"].nunique() == 1).all()


def test_oecd_fills_in_exactly_the_decided_countries():
    headline = read(HEADLINE)
    assert set(headline.loc[headline["source"] == "OECD", "country"]) == OECD_EXTENSION


def test_countries_in_the_survey_groups_have_both_sources():
    both = set(read("eurostat_ratio.csv")["country"]) & set(read("oecd_ratio.csv")["country"])
    assert OECD_OWN_SURVEY | OECD_SURVEY_NOT_CHECKED <= both
    assert not OECD_OWN_SURVEY & OECD_SURVEY_NOT_CHECKED


@pytest.mark.parametrize("path", sorted(PROCESSED_DIR.glob("layer_*.csv")), ids=lambda path: path.stem)
def test_layers_have_a_number_and_one_row_per_country_and_year(path):
    layer = read(path.name)
    assert pd.api.types.is_numeric_dtype(layer["value"])
    assert not layer.duplicated(["country", "year"]).any()


def test_outlier_flags_are_the_values_that_meet_the_rule():
    """If new data brings another outlier (or removes one), decide on it and update PROJECT_FLAGS."""
    found = check_robustness.find_outliers(read("eurostat_ratio.csv"), read("oecd_ratio.csv"))
    flagged = {(country, year) for (_, country, year), word in PROJECT_FLAGS.items() if word == "unexplained_outlier"}
    assert set(zip(found["country"], found["year"])) == flagged


@pytest.mark.parametrize("path", sorted(PROCESSED_DIR.glob("layer_*.csv")), ids=lambda path: path.stem)
def test_turkiye_2014_break_is_in_every_layer_that_covers_it(path):
    """The break is in the survey, so it holds for every figure taken from it (DATA_NOTES N3)."""
    layer = read(path.name)
    row = layer[(layer["country"] == "TUR") & (layer["year"] == 2014)]
    assert row["flag"].str.contains("break_nso").all()


def test_snapshot_shows_the_latest_value_of_each_series():
    headline = read(HEADLINE).sort_values("year").groupby("country").last()
    snapshot = read(SNAPSHOT).set_index("country")
    assert snapshot.index.is_unique

    # Ended Eurostat series follow their own rule (build_snapshot.py).
    ongoing = headline.drop(index=list(EUROSTAT_DISCONTINUED))
    assert set(snapshot.index) - EUROSTAT_DISCONTINUED == set(ongoing.index)
    assert (snapshot.loc[ongoing.index, "value"] == ongoing["value"]).all()
    # What the snapshot does show for them must come from the OECD.
    shown = snapshot[snapshot.index.isin(EUROSTAT_DISCONTINUED)]
    assert (shown["source"] == "OECD").all()


def test_no_hover_contradicts_its_tier():
    """Every value on the map: the rounded percentage must be in the tier, or say "just under"."""
    tables, *_ = build_map.load_tables()
    for name, table in tables.items():
        for _, row in table[table["trace"] != build_map.NO_DATA_TRACE].iterrows():
            percent = round(row["value"] * 100)
            same_tier = build_map.tier_index(percent / 100) == build_map.tier_index(row["value"])
            assert same_tier or f"just under {percent}%" in row["hover"], f"{row['iso3']} {name}"


def test_readme_gives_the_same_download_dates_as_the_page():
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    assert all(date in readme for date in DATA_DOWNLOADED.values())


def test_table_shows_the_same_values_as_the_map():
    tables, _, snapshot, _ = build_map.load_tables()
    latest = tables[build_map.LATEST]
    html = build_map.latest_table(latest, snapshot)
    assert html.count('<th scope="row">') == len(latest) == len(build_map.SCOPE)
    assert html.count("<td>No data</td>") == (latest["trace"] == build_map.NO_DATA_TRACE).sum()
    for _, row in snapshot.iterrows():
        name = build_map.ISO3_NAMES[row["country"]]
        assert (f'<th scope="row">{name}</th><td>{build_map.share_text(row["value"])}</td>'
                f'<td>{build_map.TIER_NAMES[build_map.tier_index(row["value"])]}</td>'
                f'<td>{row["income_year"]}</td><td>{row["source"]}</td>') in html


@pytest.mark.parametrize("filename", [HEADLINE, SNAPSHOT])
def test_downloads_on_the_site_match_the_data(filename):
    assert (PROJECT_ROOT / "site" / filename).read_text(encoding="utf-8") == (PROCESSED_DIR / filename).read_text(encoding="utf-8")


def test_map_outlines_are_on_the_site():
    build_map.check_topo_file()
