# typical-vs-average-income

How far is the typical person from the average? The median household income
as a share of the mean, across European and OECD countries.

**Live map: https://typical-vs-average-income.oganbayril.com**

![The typical person's income as a % of the average, Europe, latest year per country](images/map_latest_europe.png)

*Latest value per country, in tiers. World view: [images/map_latest.png](images/map_latest.png).
OECD values (non-European countries, and the UK's latest value) are hatched only in the live
page; these static images show them unhatched. The open circles mark OECD values whose tier
may differ under Eurostat's method.*

## The question

The average (mean) income is pulled up by the highest incomes. The median is
the income of the person in the middle. The further the median falls below
the mean, the less the "average" describes how a typical person lives.

**Headline measure:** median ÷ mean equivalised disposable income. "The
typical person has X% of the average income." A value of 0.90 means the
person in the middle has 90% of the mean.

Secondary layers (Europe only, never the headline): median income in PPS,
severe material and social deprivation, at-risk-of-poverty rate, inability to
face an unexpected expense, and difficulty making ends meet.

## Data

All figures are official statistics. The Eurostat data was downloaded on
29 December 2026, the OECD data on 23 December 2026. Both revise their figures,
so later releases can differ.

| Source | Dataset | Used for |
|---|---|---|
| Eurostat (EU-SILC) | `ilc_di03` | Median/mean ratio and median income in PPS, 37 European countries |
| OECD Income Distribution Database | `DSD_WISE_IDD@DF_IDD` | Median/mean ratio for 10 non-European OECD members (the "OECD extension") |
| Eurostat (EU-SILC) | `ilc_mdsd11`, `ilc_li02`, `ilc_mdes04`, `ilc_mdes09` | Deprivation and poverty layers |

**Each country comes from one source for its whole series.** Eurostat and
OECD values are never spliced or averaged within a country. OECD fills in
only countries Eurostat does not cover, and every OECD value carries
`source = OECD` so the map can draw it differently.

The World Inequality Database (top 10% income share) was checked and left
out: it measures pre-tax national income with tax and national-accounts
adjustments, so it cannot sit on the same scale as survey data.

### Output files

`data/processed/layer_<name>.csv`, one row per country and year, income
years 2002 onward (the EU-SILC comparability window):

| Column | Meaning |
|---|---|
| `country` | ISO-3 code |
| `year` | EU-SILC survey year; OECD years shifted +1 to match. Used to line the sources up |
| `income_year` | the year the income was earned (Eurostat: survey year - 1; OECD: as published). Used for display |
| `value` | the measure |
| `source` | `Eurostat` or `OECD` |
| `flag` | the source's flags (`break`, `provisional`, `estimated`, `low reliability`, ...) plus this project's own: `break_nso` (a break reported by the national statistics office but not flagged by Eurostat) and `unexplained_outlier`. Empty = no flag |
| `unit` | what `value` is measured in |

Layers: `median_mean_ratio` (headline), `median_income_pps`,
`severe_deprivation`, `at_risk_of_poverty`, `unexpected_expenses`,
`making_ends_meet`.

`data/processed/snapshot_median_mean_ratio.csv`: each country's latest
headline value, with a `note` column for the map. Tiers: below 0.73,
0.73-0.82, 0.82-0.90, 0.90 and above (`decisions.TIER_BOUNDARIES`, placed in
the widest gaps between countries). `tier_uncertain` is true for
OECD-sourced countries within 0.03 of a boundary (currently the USA, the
UK, New Zealand, Israel, South Korea and Canada): their tier may differ under
Eurostat's method. For countries whose
Eurostat series has ended, it shows the OECD value if that is newer
(currently the UK), otherwise the country is left out (Iceland, Kosovo).

## Data limitations

1. **Older Eurostat figures are left out.** Before EU-SILC (2003-2005
   depending on the country, 2006 for Bulgaria and Türkiye), Eurostat's series
   come from an earlier survey (ECHP) or national surveys. They are not
   comparable and are dropped, not spliced on.
2. **Eurostat and OECD income levels cannot be mixed.** For the same country
   and year the OECD median is usually 4-20% higher than Eurostat's (9 in 10
   cases), but not always: for the UK it is between 5% lower and 4% higher. The
   OECD divides household income by the square root of household size; Eurostat uses the
   "modified OECD" scale. Only the ratio (which has no unit) is used from the
   OECD, and only for countries Eurostat does not cover.
3. **Year labels differ by one.** Eurostat labels by survey year, the OECD by
   income year. OECD years are shifted +1. Checked: the shifted pairs match
   better (mean absolute difference 0.009) than unshifted ones (0.014).
4. **The ratio depends somewhat on the source.** Both sources cover 30
   countries (512 country-years). In 19 of them the OECD uses the same survey
   as Eurostat (EU-SILC), so the close agreement there (99% within 0.03) says
   little about the countries the map takes from the OECD: those all have a
   survey of their own. The fair test is the 8 countries where the OECD also
   uses a different survey. For Bulgaria, Croatia and Romania, which are not OECD
   members, the OECD's survey was not looked up, so they are listed separately:

   | OECD source | Country-years | Within 0.01 | Within 0.03 | Median difference | Largest |
   |---|---|---|---|---|---|
   | EU-SILC (19 countries) | 347 | 80% | 99% | 0.005 | 0.033 |
   | A different survey (8 countries) | 111 | 47% | 84% | 0.011 | 0.062 |
   | Not looked up (3 countries) | 54 | 80% | 100% | 0.004 | 0.024 |

   So read OECD values as about ±0.03 against the Eurostat countries, with
   about 1 in 6 further off. The Netherlands, the UK and Sweden differ
   systematically (OECD 0.02-0.04 lower). When the countries with both sources
   are ranked year by year (14 to 28 countries), a country moves 1 place at the
   median and up to 5 places in 9 cases out of 10.
   The OECD's survey per country is in its
   [source list](https://oecd.org/content/dam/oecd/en/data/datasets/income-and-wealth-distribution-databases/idd-metadata-sources-and-income-years.pdf)
   (December 2026).
   Details: `data/processed/checks/ratio_eurostat_vs_oecd*.csv`.
5. **The spread is narrow.** In the latest-year snapshot, 38 of 45
   countries sit between 0.83 and 0.94, and 25 of them within 0.836-0.890. Small differences (0.01-0.02) move countries several
   ranks, so close neighbours should not be read as clearly different.
6. **Deprivation layers are Europe only.** The OECD's "difficulty making
   ends meet" is the same EU-SILC figure republished; outside Europe it
   covers only Canada, Mexico and New Zealand for a few years.
7. **Severe material and social deprivation starts in 2015** (the EU 2030
   definition, 13 items); 2017 for Türkiye. The older "material deprivation"
   series is a different indicator and is not joined on.
8. **Coverage gaps.** No data for Bosnia and Herzegovina, Liechtenstein or
   Colombia. Kosovo: 2018 only. Eurostat stops in 2018 for the UK and in
   2020 for Iceland; their series are not topped up from the OECD. In the
   latest-year snapshot only, the UK shows the OECD value for income year
   2024, hatched. Where both sources cover the UK (survey years 2005-2018),
   the OECD ratio is 0.039 lower on average (range 0.011 to 0.061 lower),
   so the UK's snapshot value is probably understated. Iceland (the OECD
   has nothing newer) and Kosovo are grey in the snapshot. The
   OECD extension is thin for Israel (1 year used, see "Why coverage
   varies by year"), Japan (2), Australia, Mexico and Chile (every 2-3 years).
9. **Breaks in series.** Many countries have a flagged break (e.g. Germany
   2020, France 2020 and 2022, Luxembourg in 4 of the last 6 years). Flags
   are kept in the `flag` column. Türkiye's statistics office dates its last
   break to 2014, but Eurostat's data carries no flag there; every layer that
   covers 2014 marks it `break_nso` (the ratio barely moves: 0.732 to 0.740).
   The OECD changed its method for the USA (2018) and its survey for Canada
   (2012) without marking a break. The ratio moves by only about 0.002 at
   either point, so they are documented (DATA_NOTES N2), not flagged.
10. **Series checked before publishing** (not altered):
    - **Slovakia** (ratio 0.94-0.99 since 2015): plausible, but not confirmed
      by an independent source. Slovakia has the EU's lowest Gini (about 21-24)
      and the OECD gives 0.93-0.97, but all of these come from the same survey
      (EU-SILC). The 2023 value (0.990) is a one-year spike seen only in
      Eurostat's figures (OECD: 0.957) and is unexplained; it is flagged
      `unexplained_outlier`. The flag follows a written rule
      (`decisions.OUTLIER_GAP`, DATA_NOTES N4), which no other value meets. The
      rule needs an OECD value to compare with, so it cannot check 7 of the 37
      Eurostat countries. In 19 others the OECD uses the same survey, so the rule
      would miss a problem in the survey itself. 2025 has a flagged break.
    - **Malta** (0.850 in 2024 to 0.888 in 2025): Eurostat's Gini and income
      shares move the same way, but no cause was found and no second source
      covers Malta. Not flagged; its tier is the same in both years.
    - **North Macedonia** (0.85 in 2014 to 0.95 in 2024): the rise is gradual
      and matches a steady fall in the Gini (35.2 to 29.2), so it is
      consistent within Eurostat's data. No independent source covers it;
      the cause of the trend and of the 2021 break are not documented in
      anything found.
    - **Türkiye, making ends meet with difficulty** (56% in 2013, 16% in
      2017, 34% in 2022, no Eurostat break flag): partly explained.
      TurkStat's quality report says its comparable series starts in 2014,
      which matches a step down in 2013-2014 (also seen in "cannot face
      an unexpected expense", 49% to 29%). The 2017-2018 low point is not
      explained: the share answering "fairly easily" jumped from 20% to 42%
      in one year and then fell back, while the poverty rate barely moved.
      Described here as unexplained; the data carries no flag for it.
11. **Currency changes.** The OECD reports Bulgaria in euro. Irrelevant for
    the ratio, but national-currency levels should not be compared over the
    switch.
12. **Small differences in income period.** Ireland and the UK measure income
    over a recent 12-month period rather than the previous calendar year.
13. **Japan's ratio is less certain.** The OECD's source list names Japan's
    median and poverty rate as statistically precise and says some other
    figures are given "just for reference". The mean, which this ratio also
    needs, is not among the precise ones. The map says so in Japan's hover.
14. **The secondary layers have large one-year jumps without a break flag**,
    e.g. "cannot face an unexpected expense" in Estonia, 8% in 2004 to 35% in
    2005. They are not on the map. Check the list first if you use them:
    `src/probes/probe_jumps.py`, DATA_NOTES N6.

Full source checks: [DATA_NOTES.md](DATA_NOTES.md).

## Map notes

### Colours

- **One blue ramp, stronger = more.** The map measures how far the typical
  person is from the average. The stronger the blue, the further away: darkest
  on the light theme, lightest on the dark theme. So countries below 73% of the
  average have the strongest blue. Tiers and the Continuous view use the same
  blues.
- **Grey** is a country in scope with no data. **Plain land** is outside the
  project's scope.
- **Hatching** marks an OECD value (a different method from Eurostat's).
- **An open circle** marks an OECD value close enough to a tier line that its
  tier could differ under Eurostat's method.
- **A dashed outline** (Latest view) marks older data: income year 2022 or
  earlier.
- Every tier colour and the grey have at least 3:1 contrast against the land
  and the page in both themes. Neighbouring tiers stay distinguishable under
  simulated protanopia, deuteranopia and tritanopia. The colours are in
  [src/data_palette.py](src/data_palette.py).

### Table of the latest values

The map's values are only in its hover, and Plotly's year slider does not work
by keyboard. So the page repeats the latest view as a plain HTML table under
the map, for keyboard and screen-reader users. It is alphabetical, not ranked,
because close neighbours should not be read as clearly different. The yearly
values are in the CSV download.

### Why mixing income years in the Latest view is acceptable

The Latest view shows each country's most recent value, so income years range
from 2020 to 2025 (38 of 45 are 2024). A country's ratio moves slowly. In
Eurostat's yearly data, the change between two years k apart, over all
countries and years:

| Years apart | Median change | 90th percentile |
|---|---|---|
| 1 | 0.008 | 0.025 |
| 2 | 0.010 | 0.031 |
| 3 | 0.011 | 0.034 |
| 4 | 0.012 | 0.039 |

A value one year older than most typically differs by less than 0.01. Even at
four years old, 9 in 10 values have moved less than 0.04, about as much as
Eurostat and the OECD differ when their surveys differ (9 in 10 within 0.043). So an older value can only
change the picture for a country close to a tier line. The two countries
with data from income year 2022 or earlier (Australia 2020, Japan 2021) have
a dashed outline. Japan is further from a line than 9 in 10 changes of its
data's age, though only just. **Caveats:** Australia (0.861) is 0.039 below the
0.90 line, no more than the 90th-percentile four-year change (0.039), and
Montenegro (income year 2023, 0.916) is only 0.016 above it, less than the
90th-percentile one-year change (0.025). Either could be in another tier with
2024 data.
(`src/probes/probe_year_mixing.py`.)

### Why coverage varies by year

Countries with a value, per income year (yearly views):

| 2002 | 2003 | 2004 | 2005 | 2006-08 | 2009-10 | 2011 | 2012-18 | 2019-23 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | 16 | 28 | 30 | 33 | 35 | 38 | 41-43 | 40-42 | 38 | 1 |

Mostly the sources:

- **The EU survey started gradually.** EU-SILC ran in 7 countries in survey
  year 2003, most of the old EU joined in 2004 and the rest of the EU-25 in
  2005. Later: Bulgaria and Türkiye 2006, Romania 2007, Croatia 2010, North
  Macedonia 2012, Serbia and Montenegro 2013, Albania 2017, Kosovo 2018 (one
  year). Income year = survey year - 1, so income year 2002 has 8 countries.
- **The latest year is not complete yet.** Income year 2024 (survey 2025) is
  published for all EU countries, but not yet for Switzerland, Montenegro or
  North Macedonia. The OECD database has income year 2024 for most countries,
  but 2023 for Israel, 2021 for Japan and 2020 for Australia.
  Income year 2025 has only Costa Rica, so the slider stops at 2024 (Costa
  Rica still shows in the Latest view).
- **Some OECD countries are covered only every few years:** Australia and
  Mexico every 2 years, Chile every 2-3, Japan every 3 (only 2018 and 2021 are
  on the current definition). Australia has nothing after 2020 because its
  statistics office did not release its 2023-24 survey (DATA_NOTES V2).
- **Some series stop or never start:** the UK left EU-SILC after Brexit
  (last income year 2017), Iceland's Eurostat series ends in 2019, Colombia
  is not in the OECD database, and Bosnia and Herzegovina and Liechtenstein
  have no data from either source.

And two choices made here, on purpose:

- **The UK is not topped up with OECD values in the yearly views.** The OECD
  has UK income years 2018-2024, but a country's series never mixes two
  sources (different methods and year labels). They appear only in the
  Latest view, hatched.
- **Only the OECD's current income definition is used.** 40 country-years
  from 2002 onward are left out because they follow older OECD definitions:
  mostly before 2012 (USA 2005-2012, Japan 2003-2015 with gaps, Korea
  2006-2010, Australia and Mexico 3 years each), plus Israel 2011-2022. The
  OECD published those Israeli years as "previous definition" in October 2026
  and by December 2026 had relabelled them "current definition" with exactly
  the same numbers. The OECD's own source list says that after method changes
  in 2019 and 2023 Israel's data are "not strictly comparable to earlier
  years", so only 2023 is used (`decisions.OECD_EXCLUDED_YEARS`).
  The definitions split and count income components differently (the OECD
  publishes them as separate series, "income definition until 2011" and
  "since 2012"), so joining them would put a break
  inside a country's series and make its trend partly a change of method.
  Adding them with a break flag is possible later if longer non-European
  series are wanted.

The pre-EU-SILC Eurostat values that are dropped (90 values, income years
1994-2000) are all before the map's first year, so they cost nothing here.

### Base map resolution

The map uses Plotly's 1:50m outlines, made from United Nations geodata and
self-hosted in `site/topo/` (`RESOLUTION = 50` in
`src/build_map.py`), not the lighter 1:110m. At 1:110m Malta's shape is
empty, so Malta would disappear from the map despite having data. 1:110m
would be about 3.7 times faster (Edge, Europe view: a zoom/pan redraw takes
19 ms instead of 72 ms, a year change 53 ms instead of about 150 ms), and its
coastlines turn blocky when zoomed in. Details: DATA_NOTES.md, M1.

## Reproduce

Requires [uv](https://docs.astral.sh/uv/) and Python 3.13 (or
`pip install -r requirements.txt`).

```bash
uv sync
uv run python src/load_eurostat.py     # EU-SILC layers + eurostat_ratio.csv
uv run python src/load_oecd.py         # OECD ratio, all countries in scope
uv run python src/build_headline.py    # -> layer_median_mean_ratio.csv
uv run python src/check_robustness.py  # Eurostat vs OECD comparison
uv run python src/build_snapshot.py    # -> snapshot_median_mean_ratio.csv
uv run python src/report_coverage.py   # countries and years per layer
uv run python src/build_map.py         # -> site/index.html, images/*.png
```

Tests (offline, about half a minute): `uv run pytest`. They check the tier,
flag and hover rules, that the committed data is consistent, and the built page
in a real browser (Edge or Chrome): drawing, dragging, zoom, themes and Play.
Rebuild the page first, and run them after every data refresh.

The probes used to check the sources are in [src/probes/](src/probes/).

Processed data is committed (`data/processed/`); raw downloads are not.

## Licence and sources

The code is under the [MIT License](LICENSE). The data is not: it belongs to
the sources and stays under their terms. The ratios, tiers and notes were
calculated in this project from the published figures; the sources did not
review or endorse them.

- Eurostat, `ilc_di03`, `ilc_mdsd11`, `ilc_li02`, `ilc_mdes04`, `ilc_mdes09`
  ([copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice))
- OECD Data Explorer, Income Distribution Database, `DSD_WISE_IDD@DF_IDD`
  ([terms and conditions](https://www.oecd.org/en/about/terms-conditions.html))

The fonts in `site/fonts/` are under the SIL Open Font License, Plotly.js is
under the MIT License.
