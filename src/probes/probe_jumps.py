"""Large one-year jumps in the secondary layers that carry no break flag.

These layers are not on the map. The list shows where a series should be checked
before it is used: a jump this size is often a change in the survey, not in
people's lives. Nothing is changed; this only prints. Results: DATA_NOTES.md N6.

Run from the project root (after the pipeline):
    uv run python src/probes/probe_jumps.py
"""

import pandas as pd

from probe_common import select  # noqa: F401  (sets up imports and encoding)
from sources import PROCESSED_DIR

# Smallest jump to list: percentage points, or % for the income layer. Each limit
# picks out at most about 3% of the layer's one-year changes.
LIMITS = {
    "unexpected_expenses": 10,
    "making_ends_meet": 10,
    "at_risk_of_poverty": 5,
    "severe_deprivation": 5,
    "median_income_pps": 25,
}


def one_year_changes(layer):
    """Each value with the year before it (only where that year exists)."""
    data = pd.read_csv(PROCESSED_DIR / f"layer_{layer}.csv", keep_default_na=False)
    before = data[["country", "year", "value"]].assign(year=data["year"] + 1)
    data = data.merge(before, on=["country", "year"], suffixes=("", "_before"))
    data["change"] = data["value"] - data["value_before"]
    if layer == "median_income_pps":
        data["change"] = data["change"] / data["value_before"] * 100
    return data


def main():
    for layer, limit in LIMITS.items():
        data = one_year_changes(layer)
        large = data[data["change"].abs() >= limit]
        unflagged = large[~large["flag"].str.contains("break")].sort_values(["country", "year"])
        unit = "%" if layer == "median_income_pps" else "points"
        print(f"\n{layer}: {len(unflagged)} unflagged jumps of {limit} {unit} or more "
              f"(of {len(data)} one-year changes; {len(large) - len(unflagged)} more have a break flag)")
        print("  " + ", ".join(f"{row.country} {row.year} ({row.value_before:g} to {row.value:g})"
                               for row in unflagged.itertuples()))


if __name__ == "__main__":
    main()
