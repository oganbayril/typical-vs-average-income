"""The rules behind the numbers and the hover text, on small made-up examples."""

import pandas as pd
import pytest

import build_headline
import build_map
import build_snapshot
import check_robustness
import layers
import load_oecd
from decisions import OECD_EXTENSION


# --- tiers -------------------------------------------------------------------

@pytest.mark.parametrize("value, tier", [
    (0.7299, 0), (0.73, 1),
    (0.8199, 1), (0.82, 2),
    (0.8999, 2), (0.90, 3),
])
def test_a_value_on_a_boundary_belongs_to_the_upper_tier(value, tier):
    assert build_map.tier_index(value) == tier


@pytest.mark.parametrize("value, near", [
    (0.87, True),     # exactly 0.03 below 0.90; plain floating point misses it
    (0.8699, False),
    (0.70, True),     # exactly 0.03 below 0.73
    (0.6999, False),
    (0.93, True),
    (0.9301, False),
])
def test_exactly_003_from_a_boundary_counts_as_near(value, near):
    assert build_map.near_boundary(value) == near

    # The snapshot column must follow the same rule.
    snapshot = pd.DataFrame({"country": ["CAN"], "value": [value], "source": ["OECD"], "note": [""]})
    assert build_snapshot.mark_tier_uncertain(snapshot)["tier_uncertain"].iloc[0] == near


def test_eurostat_values_are_never_marked_uncertain():
    snapshot = pd.DataFrame({"country": ["FIN"], "value": [0.89], "source": ["Eurostat"], "note": [""]})
    assert not build_snapshot.mark_tier_uncertain(snapshot)["tier_uncertain"].iloc[0]


# --- hover text --------------------------------------------------------------

@pytest.mark.parametrize("value, share, tier", [
    (0.8995, "just under 90%", "82% to 90%"),   # rounds to 90% but is below the line
    (0.90, "90%", "90% or more"),
    (0.8649, "86%", "82% to 90%"),
])
def test_hover_percentage_does_not_contradict_the_tier(value, share, tier):
    row = pd.Series({"country": "AUT", "year": 2009, "income_year": 2008, "value": value,
                     "source": "Eurostat", "flag": "", "note": ""})
    hover = build_map.value_hover(row, "Austria", uncertain=False, older=False)
    assert f"The typical person has {share} of the average income" in hover
    assert f"Tier: {tier}" in hover


@pytest.mark.parametrize("years, start", [
    ([2018, 2021], "No OECD value for this year: this country has one only every few years"),
    ([2019, 2020, 2021], "Not published yet"),
])
def test_a_series_that_skips_years_is_not_called_unpublished(years, start):
    series = pd.DataFrame({"income_year": years, "source": "OECD"})
    reason = build_map.no_data_reason("JPN", "2023", {"JPN": series})
    assert reason.startswith(start)
    assert "2021" in reason


# --- flags -------------------------------------------------------------------

def test_combine_flags_keeps_each_word_once():
    assert layers.combine_flags("break; provisional", "", "break; estimated") == "break; provisional; estimated"
    assert layers.combine_flags("", "") == ""


def test_unknown_flag_letters_are_kept():
    assert layers.eurostat_flag_words("bx") == "break; x"


def small_layer():
    """Slovakia 2022-2023."""
    return pd.DataFrame({
        "country": ["SVK", "SVK"], "year": [2022, 2023], "income_year": [2021, 2022],
        "value": [0.95, 0.99], "source": "Eurostat", "flag": ["", "break"], "unit": "ratio",
    })


@pytest.fixture
def slovakia_flag(monkeypatch):
    """Only one project flag, so these tests do not depend on the current list."""
    monkeypatch.setattr(layers, "PROJECT_FLAGS", {("median_mean_ratio", "SVK", 2023): "unexplained_outlier"})


def test_project_flag_is_added_without_changing_anything_else(slovakia_flag):
    before = small_layer()
    after = layers.add_project_flags(before, "median_mean_ratio")
    assert list(after["flag"]) == ["", "break; unexplained_outlier"]
    pd.testing.assert_frame_equal(after.drop(columns="flag"), before.drop(columns="flag"))


def test_project_flag_for_a_missing_row_is_an_error(slovakia_flag):
    with pytest.raises(ValueError, match="no single row"):
        layers.add_project_flags(small_layer().head(1), "median_mean_ratio")


def test_page_shows_project_flags_in_plain_words():
    assert build_map.flag_text("break; unexplained_outlier") == "break; unusual one-year value, no explanation found"


# --- saving a layer ----------------------------------------------------------

@pytest.fixture
def saved(monkeypatch):
    """Catch what save_layer would write, so tests never touch data/processed/."""
    files = {}
    monkeypatch.setattr(layers, "save_processed", lambda df, filename: files.update({filename: df}))
    return files


def test_save_layer_drops_years_before_the_map_starts(saved):
    layer = small_layer().assign(income_year=[2001, 2002])
    layers.save_layer(layer, "test")
    assert list(saved["layer_test.csv"]["income_year"]) == [2002]


@pytest.mark.parametrize("empty", [None, ""])   # "" is how an empty CSV cell is read back
def test_save_layer_rejects_empty_values(saved, empty):
    layer = small_layer()
    layer["value"] = [0.95, empty]
    with pytest.raises(ValueError, match="empty values"):
        layers.save_layer(layer, "test")
    assert saved == {}


def test_save_layer_rejects_two_rows_for_one_country_and_year(saved):
    with pytest.raises(ValueError, match="more than one row"):
        layers.save_layer(small_layer().assign(year=2023), "test")
    assert saved == {}


# --- OECD data ---------------------------------------------------------------

def test_agreement_counts_only_countries_where_the_oecd_has_its_own_survey():
    columns = ["country", "year", "income_year", "value", "flag"]
    eurostat = pd.DataFrame([["GBR", 2018, 2017, 0.84, ""], ["NLD", 2018, 2017, 0.90, ""],
                             ["ITA", 2018, 2017, 0.88, ""]], columns=columns)
    # GBR is 0.02 off (within 0.03), NLD 0.05 off. ITA uses EU-SILC in both, so it does not count.
    oecd = eurostat.assign(value=[0.82, 0.85, 0.88])
    assert check_robustness.own_survey_agreement(eurostat, oecd) == 0.5


def outlier_years(eurostat_values, oecd_values, flags):
    """The survey years that meet the outlier rule in a made-up series from 2018."""
    years = range(2018, 2018 + len(flags))
    eurostat = pd.DataFrame({"country": "AAA", "year": years, "income_year": [year - 1 for year in years],
                             "value": eurostat_values, "flag": flags})
    return list(check_robustness.find_outliers(eurostat, eurostat.assign(value=oecd_values))["year"])


SPIKE = [0.90, 0.90, 0.95, 0.90, 0.90]
FLAT = [0.90] * 5


@pytest.mark.parametrize("eurostat, oecd, flags, found", [
    (SPIKE, FLAT, [""] * 5, [2020]),                       # only Eurostat has the spike
    (SPIKE, SPIKE, [""] * 5, []),                          # the OECD shows it too
    (SPIKE, FLAT, ["", "", "break", "", ""], []),          # Eurostat flags a break that year
    (SPIKE, FLAT, ["", "", "", "break", ""], []),          # ... or the next
    ([0.90, 0.90, 0.90, 0.95, 0.96], FLAT, [""] * 5, []),  # a step, not a one-year spike
])
def test_outlier_rule(eurostat, oecd, flags, found):
    assert outlier_years(eurostat, oecd, flags) == found



def test_israel_before_2023_is_left_out():
    data = pd.DataFrame({"country": ["ISR", "ISR", "ISR", "USA"], "income_year": [2011, 2022, 2023, 2022]})
    kept = load_oecd.drop_excluded_years(data)
    assert list(zip(kept["country"], kept["income_year"])) == [("ISR", 2023), ("USA", 2022)]


def test_oecd_may_only_fill_in_the_decided_countries():
    build_headline.check_extension(set(OECD_EXTENSION))   # no error
    with pytest.raises(ValueError, match="FRA"):
        build_headline.check_extension(OECD_EXTENSION | {"FRA"})
    with pytest.raises(ValueError, match="JPN"):
        build_headline.check_extension(OECD_EXTENSION - {"JPN"})
