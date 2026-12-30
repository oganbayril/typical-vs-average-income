# Data notes

Source checks for the candidate measures. Verified 2026-10-16 (coverage in
sections 1 and 2 updated 2026-12-23, except WID and How's Life) by downloading
each dataset (Eurostat, OECD) or reading only the needed files out of the WID
bulk zip. Scope = same country list as food-housing-spending-share: EU27, EFTA,
UK, candidates (incl. Kosovo, Bosnia) and all 38 OECD members.

Year conventions used below:
- **Eurostat** years are **survey years**. The income behind them is from the
  year before (except Ireland and the UK, which use a rolling 12 months).
- **OECD IDD** years are **income years**.
- **WID** years are income years.

## 1. Datasets

| Measure | Source | Code | Filter used | Unit | Latest |
|---|---|---|---|---|---|
| Median income | Eurostat | `ilc_di03` | `statinfo=MED_EI, age=TOTAL, sex=T` | EUR, NAC, **PPS** | 2025 |
| Mean income | Eurostat | `ilc_di03` | `statinfo=MEAN_EI`, same | EUR, NAC, PPS | 2025 |
| Median and mean income | OECD | `OECD.WISE.INE,DSD_WISE_IDD@DF_IDD` | `MEASURE=INC_DISP, STATISTICAL_OPERATION=MEDIAN/MEAN, AGE=_T, METHODOLOGY=METH2012, DEFINITION=D_CUR` | `XDC_HH_EQ` (national currency per equivalised household), current prices | 2024 (CHE, ISR, NOR 2023; DNK 2022; JPN 2021; AUS 2020; ISL 2019; CRI 2025) |
| Severe material and social deprivation rate | Eurostat | `ilc_mdsd11` | `age=TOTAL, sex=T, unit=PC` | % of population | 2025 |
| At-risk-of-poverty rate (60% of median) | Eurostat | `ilc_li02` | `statinfo=MED_EI, rskpovth=B_60, age=TOTAL, sex=T, unit=PC` | % | 2025 |
| Can't face unexpected expenses | Eurostat | `ilc_mdes04` | `hhcomp=TOTAL, rskpovth=TOTAL, unit=PC` | % | 2025 |
| Making ends meet with (great) difficulty | Eurostat | `ilc_mdes09` | `lev_diff=GRT` (+ `DIF`), `hhcomp=TOTAL, rskpovth=TOTAL` | % | 2025 |
| At risk of poverty or social exclusion (AROPE, 2021 definition) | Eurostat | `ilc_peps01n` | `age=TOTAL, sex=T, unit=PC` | % | 2025 |
| Difficulty making ends meet | OECD How's Life | `OECD.WISE.WDP,DSD_HSL@DF_HSL_CWB`, `MEASURE=1_5` | `AGE=_T, SEX=_T` | % of population aged 16+ | 2025 |
| Top 10% income share | WID | `sptincj992`, percentile `p90p100` | from `WID_data_<CC>.csv` | share (0-1) of pretax national income, adults 20+, equal-split | 2024 |
| Top 10% share, post-tax disposable | WID | `sdiincj992`, `p90p100` | same | share (0-1) | 2024 |

Other things checked along the way:
- `ilc_di12` (Gini) is available, 2014-2025.
- Eurostat flags seen: `b` = break in series, `p` = provisional (LT 2024-25),
  `u` = low reliability (in `mdes04`/`mdes09` sub-cells).
- OECD IDD flags: `OBS_STATUS=P` (provisional), only NLD 2024 in the series used
  in October; no flags at all in the December download.
- WID has its own data-quality grade per observation (0-5, last column
  `data_quality`) and an average per series in the metadata (`avg_quality`).

## 2. Coverage matrix

Ranges are first-last year with data. "—" = no data. Gaps inside a range are
listed. "SILC set" = `ilc_li02`, `ilc_mdes04`, `ilc_mdes09`, which follow the
same years as `ilc_di03` unless noted. Eurostat years before 2003-2005 come
from an older survey (ECHP) and are left out here (see issue E1).

| Country | Eurostat income `ilc_di03` (survey yr) | MSD `ilc_mdsd11` | SILC set | OECD IDD (income yr) | WID top 10% (avg quality) |
|---|---|---|---|---|---|
| Austria | 2003-2025 | 2015-2025 | same | 2007-2024 | 1980-2024 (4.2) |
| Belgium | 2003-2025 | 2015-2025 | same | 2018-2024 (2003-17 old definition) | (3.5) |
| Bulgaria | 2006-2025 | 2015-2025 | same (2005 in `mdes04`, `mdes09` left out, see A5) | 2006-2024 | (2.8) |
| Croatia | 2010-2025 | 2015-2025 | same | 2009-2024 | (3.5) |
| Cyprus | 2005-2025 | 2015-2025 | same | — | (3.0) |
| Czechia | 2005-2025 | 2015-2025 | same | 2004-2024 | (3.6) |
| Denmark | 2003-2025 | 2015-2025 | same | 2011-2022 | (3.3) |
| Estonia | 2004-2025 | 2015-2025 | same | 2013-2024 (2003-12 old) | (3.7) |
| Finland | 2004-2025 | 2015-2025 | same | 1987-2024 | (3.4) |
| France | 2004-2025 | 2015-2025 | same | 2020-2024 (2011-20 old) | (4.8) |
| Germany | 2005-2025 | 2015-2025 | same | 2008, 2011-2024 | (3.5) |
| Greece | 2003-2025 | 2015-2025 | same | 2003-2024 | (3.7) |
| Hungary | 2005-2025 | 2015-2025 | same | 2004-2024 | (2.8) |
| Ireland | 2003-2025 | 2015-2025 | same | 2003-2024 | (3.6) |
| Italy | 2004-2025 | 2015-2025 | same | 2003-2024 | (3.8) |
| Latvia | 2005-2025 | 2015-2025 | same | 2004-2024 | (3.0) |
| Lithuania | 2005-2025 | 2015-2025 | same | 2004-2024 | (3.0) |
| Luxembourg | 2003-2025 | 2015-2025 | same | 2015-2024 (2003-14 old) | (3.4) |
| Malta | 2005-2025 | 2015-2025 | same | — | (2.5) |
| Netherlands | 2005-2025 | 2015-2025 | same | 2011-2024 | (3.6) |
| Poland | 2005-2025 | 2015-2025 | same | 2005-2024 | (3.6) |
| Portugal | 2004-2025 | 2015-2025 | same | 2003-2024 | (3.6) |
| Romania | 2007-2025 | 2015-2025 | same | 2006-2024 | (3.0) |
| Slovakia | 2005-2025 | 2015-2025 | same | 2004-2024 | (3.0) |
| Slovenia | 2005-2025 | 2015-2025 | same | 2004-2024 | (3.4) |
| Spain | 2004-2025 | 2015-2025 | same | 2007-2024 (2003-06 old) | (3.5) |
| Sweden | 2004-2025 | 2015-2025 | same | 2013-2024 | (3.5) |
| Iceland | 2004-2020 | 2015-2020 | same | 2003-2019 | (3.3) |
| Liechtenstein | — | — | — | — | (0.0, no own data) |
| Norway | 2003-2025 | 2015-2025, no 2016 | same | 2004, 2008-2023 | (3.4) |
| Switzerland | 2007-2024 | 2015-2024 | same | 2006-2023 | (3.5) |
| United Kingdom | 2005-2018 | 2015-2018 | same | 2002-2024 | (3.4) |
| Albania | 2017-2025 | 2017-2025 | same | — | (2.3) |
| Bosnia and Herzegovina | — | — | — | — | (2.2) |
| Kosovo | 2018 only | — | 2018 (`li02` 2018-19) | — | (2.1, WID code `KS`) |
| Montenegro | 2013-2024 | 2015-2024 | same | — | (1.0) |
| North Macedonia | 2012-2024 | 2015-2024 | 2010-2024 | — | (1.0) |
| Serbia | 2013-2025 | 2015-2025, no 2016 | same | — | (3.0) |
| Türkiye | 2006-2025 | 2017-2025 | same; `mdes04` no 2010, `mdes09` no 2010, 2019 | 2011-2015, 2017-2024 | (2.8) |
| Australia | — | — | — | 2012-2020, every 2 yrs | (5.0) |
| Canada | — | — | (How's Life: 2018, 2021) | 1976-2024 | (5.0) |
| Chile | — | — | — | 2009-2024, 8 yrs | (2.6) |
| Colombia | — | — | — | **— (not in IDD)** | (3.1) |
| Costa Rica | — | — | — | 2010-2025 | (3.9) |
| Israel | — | — | — | 2023 only (2011-22 left out, see U2) | (1.9) |
| Japan | — | — | — | 2018, 2021 | (1.4) |
| Mexico | — | — | (How's Life: 2021) | 2012-2024, every 2 yrs | (2.5) |
| New Zealand | — | — | (How's Life: 2008-21, 7 yrs) | 2006-2024 | (4.9) |
| South Korea | — | — | — | 2011-2024 | (3.4) |
| United States | — | — | — | 2013-2024 | (5.0) |

WID covers every country listed for 1980-2024 (it imputes where it lacks
data, which is why the quality grade matters). The latest year (2024) is
graded 1 (projection) for DE, MT, KS and CO, but not for TR (3) or US (5).

Break flags (`b`) in `ilc_di03` since 2006: AT 2008, BE 2019, BG 2016,
CY 2008, DE 2020, DK 2011/2020, EE 2014, ES 2008, FR 2008/2020/2022, HR 2023/2024,
HU 2019, IE 2019/2020, LU 2016/2020/2021/2022/2025, NL 2016, SE 2008, SK 2025,
CH 2014, NO 2021/2023, UK 2012/2017, MK 2021. Most also show up in the other
SILC datasets. `ilc_mdsd11` has fewer: DE 2020, FR 2020/2022, HU 2019,
IE 2019/2020, LU 2020-22/2025, NO 2021, MK 2021. No break flags for Türkiye in
any dataset checked. The 13 flags from 2003-2005 are left out of this list: each marks
a country's first EU-SILC year. (Corrected 2026-12-29: ES 2008 was missing.)

## 3. Issues

**E1. Don't splice ECHP and EU-SILC.** `ilc_di03` and `ilc_li02` go back to
1995 for old member states, but up to about 2001 the figures come from the
older survey (ECHP). They carry a `b` flag at 2003-2005 and the series have
gaps in between. Start Eurostat series at the first EU-SILC year.

**E2. Never mix Eurostat and OECD income levels.** The OECD median is usually
4-20% higher than Eurostat's for the same country and year, but not always (corrected
2026-12-30, see A3). Example for 2021 income,
national currency: Germany 24,925 vs 28,160; Türkiye 29,477 vs 35,830. The
likely cause is that OECD divides by the square root of household size, while
Eurostat uses the "modified OECD" scale. The PPS unit also exists only in
Eurostat.

**E3. Year labels differ by one.** Eurostat survey year N ≈ OECD year N-1.
After that shift, median/mean ratios agree to within 0.01 for EL, ES, IT, CH,
BG, FR and DE (2021), but differ by 0.02-0.03 for SE, TR and PL.

**E4. Median/mean ratio has no unit.** Currency and PPS cancel out. But the
equivalence scale (E2) still affects it slightly, so even the ratio should
come from one source per map. If OECD is used for non-European members, it is
a different source and needs a visible note.

**E5. Deprivation measures are effectively Europe-only.** OECD How's Life
"difficulty making ends meet" is the Eurostat figure republished (`GRT` + `DIF`
match exactly for DE, FR and TR). Outside Europe it only has Canada (2
years), Mexico (1) and New Zealand (7). With a deprivation measure, about 11
OECD members would be grey on the map.

**E6. MSD starts in 2015.** `ilc_mdsd11` uses the EU 2030 definition with 13
items, so there is no longer series. For Türkiye it starts in 2017. The older
"material deprivation" series is a different indicator.

**E7. WID measures a different thing from the surveys.** It uses pretax
national income, adults 20+, income split equally within couples, and
combines surveys, tax data and national accounts. Top-10% shares are much
higher than survey-based figures (2024: Türkiye 0.544, Germany 0.377,
US 0.468, Colombia 0.599). Never compare them with an S80/S20 or a survey
share. Other caveats:
- Liechtenstein is graded 0 throughout (imputed from the region).
- ME and MK average grade 1.0; JP 1.4; IL 1.9.
- Post-tax `sdiincj992` for 2019-2022 is extrapolated from the 2019 ratio
  (per WID metadata), so it's not usable for recent years.

**E8. Gaps in the country list.**
- Bosnia and Herzegovina and Liechtenstein: no Eurostat or OECD data.
- Kosovo: Eurostat 2018 only.
- UK: Eurostat stops in 2018; OECD runs to 2024.
- Iceland: Eurostat stops in 2020.
- Colombia: not in OECD IDD.
- Japan: 2 IDD years; Israel: 1 IDD year used (see U2).

**E9. Currency switch.** OECD reports Bulgaria in EUR (Eurostat NAC 9,020 vs
OECD 5,234 for the same year). This is fine for ratios, but watch for it if
national currency levels are ever used.

**E10. Odd series to check before use. Not fixed.**
- Türkiye "great difficulty or difficulty making ends meet" goes from 56.5%
  (2013) to 16.2% (2017), then back to 34.0% (2022), with no break flag.
- North Macedonia's median/mean ratio rises from 0.87 (2015) to 0.95 (2024);
  there is a break flag in 2021.
- Slovakia's ratio is 0.94-0.99 for 2015-2024, peaking at 0.990 in 2023, and
  has a break in 2025. It is consistently very compressed, so this is
  probably real, but it is the extreme of the range.

## 4. First look at the numbers (Eurostat, survey year 2024, 33-34 countries)

| Measure | Min | Median | Max | Lowest | Highest |
|---|---|---|---|---|---|
| Median/mean ratio | 0.677 | 0.886 | 0.978 | TR, BG, LT | NO, MK, SK |
| Median income, PPS | 8,971 | 20,800 | 37,781 | RS, MK, TR | CH, NO, LU |
| Severe material and social deprivation, % | 1.8 | 4.5 | 17.2 | SI, HR, LU | EL, BG, RO |
| At risk of poverty, % | 9.5 | 16.4 | 22.2 | CZ, BE, DK | BG, MK, TR |
| Can't face unexpected expenses, % | 16.9 | 28.7 | 48.0 | NL, MT, CZ | BG, MK, ME |
| Ends meet with (great) difficulty, % | 7.3 | 17.3 | 66.7 | NL, DE, LU | BG, MK, EL |

Spearman rank correlation across countries: the median/mean ratio is close to
0 with every other measure (-0.40 with poverty rate, about -0.1 to 0 with the
rest). The deprivation measures move together (0.47-0.71) and against median
PPS income (-0.61 to -0.79).

## 5. Checks after building the pipeline (2026-10-19)

Scripts: `src/check_robustness.py`, `src/probes/probe_suspicious.py`.

**R1. The year shift is right.** OECD income year N paired with Eurostat
survey year N+1: mean absolute difference 0.0091 (433 pairs). Unshifted:
0.0134 (422 pairs).

**R2. Eurostat vs OECD ratio, same country and year** (27 countries):
- 71% of pairs within 0.01, 95% within 0.03; median 0.0057, 90th
  percentile 0.0206, max 0.0622. Mean signed difference -0.001 (no overall
  bias).
- Per country (mean absolute difference): within 0.01 for 20 countries;
  0.01-0.03 for LUX, POL, DEU, SWE, TUR, NLD; over 0.03 for GBR (0.040, OECD
  always lower).
- Systematic: NLD (OECD -0.03 on average, -0.06 in 2024), SWE (-0.023),
  GBR (-0.040), TUR (+0.024). Germany is close on average, but 2024 differs
  by +0.032.
- Ranks (years with 10+ countries in both): a country moves 1 place at the
  median, 4 at the 90th percentile, 14 at most (NLD 2024: 9th in Eurostat,
  23rd in OECD).

**R3. Suspicious series** (data not altered):
- **Türkiye, making ends meet.** All six answers move together: "fairly
  easily" goes from 20% (2016) to 42% (2017) and back to 20% (2022), so the
  whole distribution shifts, not just neighbouring answers. Eurostat flags
  no break. TurkStat's SILC quality report (Eurostat metadata
  `ilc_simsilc_tr`) gives "Length of comparable time series = 2024 - 2014 +
  1", i.e. a break in 2014 that the database does not flag. That matches the
  2013-2014 step (also in `ilc_mdes04`: 49.0% to 29.0%). Nothing found
  explains 2017-2018. The poverty rate stays at 22-23% throughout.
  **Verdict:** 2014 step explained by an undocumented-in-database break;
  2017-2018 unexplained.
  - Consequence for the headline: Türkiye's median/mean ratio before 2014
    sits before that same break, without a flag in the data.
- **Slovakia, ratio 0.94-0.99.** Gini 20.9-24.3 (2015-2024), the lowest in
  the EU. OECD IDD gives 0.933-0.969 for the same years, but from the same survey
  (EU-SILC), so it is not an independent confirmation (corrected 2026-12-30, see
  A1). 2023 = 0.990: in Eurostat only
  (OECD 0.957). The median rose 4.5% while the mean rose 2.1%. The SK
  quality report lists no break up to 2024. 2025 has a `b` flag (ratio
  0.937, Gini 23.0). **Verdict:** level plausible (lowest Gini in the EU) but not
  independently confirmed, 2023 spike unexplained.
- **North Macedonia, ratio 0.845 (2014) to 0.950 (2024).** Gini falls
  steadily from 35.2 to 29.2 over the same years. Mean and median both grow
  every year; the ratio rises because the median grows faster. Break flag in
  2021 (Gini 31.4 to 30.3, a small step). No OECD or other independent
  series to compare with; Eurostat's metadata page for MK was not found.
  **Verdict:** internally consistent trend; cause not verified; 2021 break
  unexplained.

**R4. Year labels after the shift.** Costa Rica's latest OECD income year
(2025) becomes survey year 2026, one year past the latest Eurostat year.
Canada's OECD series starts in 1977, long before any Eurostat data.

## 6. Decisions and checks (2026-10-21)

**D1. Latest-year snapshot for ended Eurostat series** (`build_snapshot.py`,
`decisions.EUROSTAT_DISCONTINUED`). UK, Iceland and Kosovo keep their
Eurostat history unchanged. Only in the snapshot, the OECD value is used,
marked `source = OECD`, if it is newer than Eurostat's last year.
- UK: Eurostat ends with survey year 2018. The snapshot shows OECD survey
  year 2024 (income 2023): 0.804. Measured offset where both exist (survey
  years 2005-2018): OECD minus Eurostat = -0.039 on average, -0.061 to
  -0.011. On Eurostat's method the UK would probably be about 0.84.
- Iceland: Eurostat ends 2020; OECD's latest is also 2020 (income 2019).
  Not newer, so it is grey.
- Kosovo: not an OECD member, so it is grey. (Kosovo was added to the rule
  by analogy; the decision named only the UK and Iceland.)

**D2. Project flags** (`decisions.PROJECT_FLAGS`, appended to the flag
column; values and source flags unchanged):
- `break_nso`: Türkiye 2014, making-ends-meet layer (every layer that covers 2014
  since 2026-12-29, see N3). Source: TurkStat SILC
  quality report on Eurostat's metadata page `ilc_simsilc_tr`, 15.2.1
  "Length of comparable time series = 2024 - 2014 + 1 = 11 years".
- `unexplained_outlier`: Slovakia 2023, headline ratio (0.990; OECD 0.957).
  The rule behind it was written down later, see N4.

**D3. income_year column** in every layer (Eurostat survey year - 1, OECD as
published), used for display. Layer files keep income years 2002 onward
only. This drops 26 early Canada values (1976-2001), which stay in
`oecd_ratio.csv`. Costa Rica's latest value now displays as income year
2025.

**T1. Tier boundaries vs the ±0.03 source uncertainty**
(`src/probes/probe_tiers.py`, snapshot of 45 countries, income years
2020-2025, 39 of them 2023-2024; corrected 2026-10-21, first noted as 41).
- No boundary can be fully robust. The widest gap between neighbouring
  countries is 0.0575 (TUR 0.700 to MEX 0.758). Even at its midpoint, Mexico
  is 0.0275 away. A boundary with nobody within 0.03 would need a gap of at
  least 0.06.
- Gaps of 0.03 or more exist only below 0.84: 0.729, 0.775, 0.820
  (midpoints). Above that there is one gap of 0.018 (FIN 0.890 to NLD
  0.907, midpoint 0.8985). Between 0.836 and 0.890 sit 25 countries, with no
  gap over 0.008.
- Countries within ±0.03 of a boundary: 0.73 → 1 (MEX, OECD); 0.82 → 8 (2
  OECD: USA, GBR); 0.90 → 21 (3 OECD: ISR, KOR, CAN); 0.85 → 18 (5 OECD);
  0.80 → 3 (2 OECD).
- The UK's offset (-0.039) is larger than its distance to 0.82 (0.016), so
  its tier at that boundary depends on the source.

**D4. Tiers chosen (2026-10-21): scheme B**, boundaries 0.73 / 0.82 / 0.90
(`decisions.TIER_BOUNDARIES`). The snapshot gets `tier_uncertain = True` for
OECD-sourced countries within 0.03 (`decisions.SOURCE_UNCERTAINTY`) of a
boundary, with the note "Tier may differ under Eurostat's method": MEX,
USA, GBR, ISR, KOR, CAN. Eurostat countries are not marked, since the
±0.03 measures the difference between sources, not sampling error. Values
are unchanged. Kosovo stays grey (confirmed).

## 7. Map checks (2026-10-21)

**Y1. Mixing income years in the latest view**
(`src/probes/probe_year_mixing.py`, `src/year_changes.py`). This is the
absolute change in a country's Eurostat ratio between income years t-k and t,
across all countries and years:

| k years | pairs | median | 90th pct | median, no break inside | 90th pct, no break inside |
|---|---|---|---|---|---|
| 1 | 681 | 0.008 | 0.025 | 0.008 | 0.023 |
| 2 | 645 | 0.010 | 0.031 | 0.010 | 0.030 |
| 3 | 609 | 0.011 | 0.034 | 0.011 | 0.034 |
| 4 | 573 | 0.012 | 0.039 | 0.012 | 0.038 |

The ratio moves slowly. Data one year old (2023 vs most countries' 2024)
typically differs by less than 0.01. At four years old, 1 in 10 values has
moved by about 0.04, as much as the two sources differ. Of the five
countries with older data (income year 2022 or earlier: AUS 2020, JPN 2021,
MEX, CHL, NZL 2022), only Mexico is close enough to a line (0.027 from 0.73)
that a typical change could put it in another tier. The map gives these
five a dashed outline and "Older data: income year X" in the hover.

**M1. Base map resolution** (`build_map.RESOLUTION`). Measured in Edge at
1280 px, Europe view:

| | 1:50m (kept) | 1:110m |
|---|---|---|
| Points in the drawn outlines | 27,035 | 8,302 |
| One redraw while zooming/panning (median of 15) | 72 ms | 19 ms |
| Switching year (full redraw) | 146-169 ms | 53 ms |
| Malta | drawn | empty shape (not visible) |

At 110m, zoom and pan reach about 50 frames a second instead of about 14.
Coastlines become visibly coarse when zoomed in (small islands turn into
triangles), and Malta, which has data, disappears. Kept at 50 for now.

**M2. Decorations (hatching, older outline) only run after redraws.** They
are re-applied on Plotly's afterplot and animated events, coalesced to one run
per screen frame. Measured: 1 run on load, 0 extra runs over 60 hover moves
and a wheel zoom, +1 for a view preset, +1 for a theme change (four restyles
coalesced into one).

**M3. Map files (2026-12-23).**
- The outlines are self-hosted (`site/topo/world_50m.json`). Before, the page
  loaded them from Plotly's CDN, and the map was blank when that failed. The
  CDN's file has no version in its address and does change: the copy taken on
  2026-12-23 differs slightly from the one released with plotly.js 4.1.1 (a few
  outline points in 33 countries, same country codes).
- Source of the outlines: United Nations geodata for countries and coastlines,
  since plotly.js 3.1 (Natural Earth before).
- The page uses plotly.js's "geo" bundle (maps only) instead of the full
  library: 5.2 MB to 1.8 MB,
  or 1.51 MB to 0.50 MB compressed.

## 8. OECD data refresh (2026-12-23)

Coverage in sections 1 and 2 was updated to this download. The checks and
decisions in sections 3-7 describe the October 2026 data and are left as
written, as the evidence behind each decision. U3 repeats the ones that matter.
The Eurostat layers did not change in a new download on 2026-12-23.

**U1. What changed in the OECD data** (OECD-sourced values on the map):
- New: income year 2024 for CAN, CHL, KOR, MEX, NZL and USA, and 2023 for NZL.
- Revised: 12 values (CAN, CHL, NZL, USA), by at most 0.003.
- UK, latest view only: 0.804 (income 2023) to 0.831 (income 2024). It moves up
  a tier, to 0.82-0.90. With the measured offset (-0.039) it would be about
  0.87 on Eurostat's method, the same tier.
- `tier_uncertain`: MEX no longer (0.777), NZL now (0.871, 0.029 from 0.90).

**U2. Israel 2011-2022 relabelled, not recalculated. Left out.** In October the
OECD published these years as "previous definition" (`D_INC`). They now carry
`D_CUR`, the current definition, but all 12 means and medians are identical to
the October ones. From 2022 to 2023 the mean rises 19.5% and the median 19.7%,
against 8.6% and 9.3% the year before, which suggests a break. The OECD flags
none. The ratio barely moves (0.870 to 0.872). Not known: whether the old label
or the new one is right. The project uses one definition per series, so the
years stay out (`decisions.OECD_EXCLUDED_YEARS`) until the OECD confirms they
are comparable. The latest view is not affected. **Answered 2026-12-29: they are
not, see V3.**

**U3. Earlier checks, repeated:**
- Year shift: mean absolute difference 0.0089 shifted (458 pairs), 0.0135
  unshifted (447 pairs). Still right.
- Eurostat vs OECD: 72% of pairs within 0.01, 96% within 0.03, largest 0.0622.
- Tiers: 0.73 and 0.82 are still in the two widest gaps between countries (TUR
  0.700 to MEX 0.777; BGR 0.793 to GBR 0.831). 0.90 is still in the only gap
  that splits the central cluster (FIN 0.890 to NLD 0.907). Scheme B is kept.
- Older data (income 2022 or earlier): only AUS and JPN are left. MNE (2023,
  0.916) is close enough to 0.90 that a typical one-year change could move it.
  So is AUS for a four-year change (added 2026-12-30, see A4).

## 9. Corrections after a review (2026-12-29)

No value, tier or flag changed; only explanations did. Main evidence for V1 and
V3: OECD, "Metadata on OECD Income Distribution Database (IDD)", version December
2026
(https://oecd.org/content/dam/oecd/en/data/datasets/income-and-wealth-distribution-databases/idd-metadata-sources-and-income-years.pdf).
It lists the survey behind each country's figures.

**V1. "Within ±0.03 in 96% of cases" was too optimistic for the OECD countries.**
For 19 of the 27 countries in the comparison (R2, U3) the OECD uses EU-SILC, the
survey Eurostat uses. Those pairs mostly test the equivalence scale, not the
survey. All ten extension countries and the UK have a national survey, so the fair
comparison is the 8 countries where the OECD also uses a national survey or
register (DEU, DNK, FIN, FRA, GBR, NLD, NOR, SWE; `decisions.OECD_OWN_SURVEY`):

| OECD source | Pairs | Within 0.01 | Within 0.03 | Median | 90th pct | Max |
|---|---|---|---|---|---|---|
| EU-SILC (19 countries) | 347 | 80% | 99% | 0.0050 | 0.0143 | 0.0331 |
| A different survey (8 countries) | 111 | 47% | 84% | 0.0109 | 0.0428 | 0.0622 |

- The page, the hover note and the README now say 84%. The page and the note
  calculate it from the data (`check_robustness.own_survey_agreement`).
- The circle rule stays at ±0.03. At ±0.05 all 11 OECD values in the latest view
  would get a circle, which would no longer tell countries apart.
- Still a rough guide: it rests on 8 European countries, and all 18 differences over
  0.03 come from three of them (GBR 10, NLD 6, SWE 2).

**V2. "Not published yet" was wrong for Australia and Japan.** The yearly views said
this for Australia 2021-2024 and Japan 2022-2024.
- Japan: the OECD has a value only every three years (2006, 2009, 2012, 2015, 2018,
  2021), so 2022 and 2023 will never come.
- Australia: the statistics office (ABS) did not release its 2023-24 survey because
  of problems with the questionnaire and data collection. The next results, for
  2025-26, are expected from mid-2027. Source: ABS media statement "Survey of Income
  and Housing results will not be released"
  (https://www.abs.gov.au/media-centre/media-statements/survey-income-and-housing-results-will-not-be-released),
  read through search results on 2026-12-29 because the page itself was down. The ABS
  website is expected back on 4 January 2027: check the statement then.
- The hover now says "only every few years" for any series that skips years, and
  Australia has its own note (`build_map.COUNTRY_NOTES`).

**V3. Israel: the OECD confirms the years are not comparable** (answers U2). The
source list says: "In 2019 and 2023 several methodological changes were implemented
in HES and data are not strictly comparable to earlier years." (HES is Israel's
household expenditure survey.) So leaving out 2011-2022 was right. The API still has
no break flag. The hover note now gives this reason instead of the relabelling.

## 10. Points not documented before (2026-12-29)

No value or tier changed. The only change in the data files is the flag in N3. The
Eurostat layers were downloaded again that day and did not change either.
"OECD source list" is the document named in section 9.

**N1. Japan: the OECD does not vouch for the mean.** The source list says: "Median
disposable income of entire population and After taxes/transfers headcount ratio
(Poverty) are published result of the 'Comprehensive Survey of Living Conditions'
proven to be statistically precise. Some other numbers are not proven to be
statistically precise and they are submitted just for reference."
- The mean is not named, but it is not among the precise ones, and the ratio needs it.
- Both Japanese values are affected: 0.872 (income year 2018) and 0.864 (2021).
- Kept, with a note in Japan's hover (`build_map.COUNTRY_NOTES`).

**N2. USA and Canada: changes the OECD does not mark as breaks.**

| Country | Change (OECD source list) | Ratio before | Ratio after |
|---|---|---|---|
| USA | From 2018, property tax and federal housing subsidies are no longer included | 0.807 (2017) | 0.806 (2018) |
| Canada | Survey of Labour and Income Dynamics to 2011, Canadian Income Survey from 2012 | 0.883 (2011) | 0.885 (2012) |

Years are income years. No flag: the OECD marks no break, and neither step is larger
than a normal yearly change (median 0.008). A step this small does not prove that the
change had no effect, only that none is visible.

**N3. Türkiye 2014: the break flag now covers every layer** (extends D2). TurkStat's
quality report gives the comparable series as starting in 2014 for the whole survey,
not for one question. So `break_nso` is now also in the headline ratio, median
income, poverty rate and unexpected expenses (severe deprivation starts in 2017).
- Headline: 0.732 (2013) to 0.740 (2014), so the break hardly shows.
- Unexpected expenses: 49% to 29%, where it matters most.
- The map now writes project flags in plain words (`build_map.FLAG_TEXT`).

**N4. The outlier flag now follows a written rule.** Slovakia 2023 was first picked by
eye, which left open why no other value had the flag. A Eurostat ratio gets
`unexplained_outlier` if all three hold (`check_robustness.find_outliers`):
1. it is above both neighbouring years, or below both;
2. Eurostat has no break flag that year or the next;
3. its distance to the OECD value is more than 0.025 away from that country's usual
   (median) distance, so the second source does not show the spike.

Only Slovakia 2023 meets it (0.030 away from the usual distance). Limits:
- The rule was written after the value was found, and 0.025 (about the 90th percentile
  of one-year changes) is a choice. At 0.020 six more values would qualify: BGR 2011,
  DEU 2012, DEU 2021, GRC 2013, NLD 2022, SVK 2018.
- Condition 3 needs an OECD value. The rule can test 239 of the 328 one-year spikes,
  and none in the 7 countries with Eurostat data only (ALB, CYP, MKD, MLT, MNE, SRB,
  XKX). (Corrected 2026-12-30: BGR, HRV and ROU do have OECD values, see A2.)
- In 19 countries the OECD uses EU-SILC too. There the rule can find a difference in how
  the figures were calculated, but not a problem in the survey itself (A1).
- A series' first and last year cannot be tested: a spike needs a year on both sides.
- A test fails if a data refresh makes the flags and the rule disagree.

**N5. Large moves that no second source can check.**
- One-year spikes of 0.025 or more without an OECD value: CYP 2014 (0.782), CYP 2018
  (0.872), CYP 2019 (0.832). Not flagged, because nothing shows whether they are real.
  (BGR 2008 and HRV 2013 were listed here until 2026-12-30, see A2.)
- **Malta 2025**: 0.850 to 0.888, no Eurostat flag. The median rose 11.8% and the mean
  7.0%. Eurostat's other figures agree: Gini 31.3 to 29.2, S80/S20 5.07 to 4.49, top 10%
  share 24.1% to 22.8%, and the median rose in every age group. They come from the same
  survey, so this rules out a slip in one table, not a problem with the sample. Malta's
  statistics office reports the same fall in the Gini (release NR 071/2026, read through
  search results). Its quality report mentions a new sampling frame, but from the 2023
  survey, not 2025. No cause found. The tier is the same in both years (82-90%).
- **Hungary 2025** also moved a lot, 0.906 to 0.861, and changed tier. The OECD shows
  it too (0.869). That is the same survey (EU-SILC), so it rules out a slip in
  Eurostat's calculation, not a problem in the survey (corrected 2026-12-30, see A1).

**N6. The secondary layers have large jumps without a break flag**
(`src/probes/probe_jumps.py`). These layers are not on the map. The limits pick out
at most about 3% of each layer's one-year changes:

| Layer | Limit | Jumps without a flag | Largest |
|---|---|---|---|
| Unexpected expenses | 10 points | 19 | MKD 2011 (35% to 64%), EST 2005 (8% to 35%), BGR 2008 (79% to 57%) |
| Making ends meet | 10 points | 12 | TUR 2017 (33% to 16%), CYP 2017 (60% to 44%), MNE 2023 (50% to 38%) |
| At risk of poverty | 5 points | 1 | LVA 2010 (26% to 21%) |
| Severe deprivation | 5 points | 5 | BGR 2018 (30% to 22%), MNE 2019 (28% to 21%), MNE 2022 (24% to 18%) |
| Median income (PPS) | 25% | 5 | BGR 2008 (+44%), TUR 2024 (+34%), SRB 2025 (+29%) |

- Some are probably real (Latvia after the 2008 crisis), others probably a change in the
  question or the survey (Estonia 2005 is its second survey year). These are guesses: the
  causes were not looked up one by one.
- Not flagged, because a size limit alone does not show that a series is broken. Look
  up the cause before using one of these series on its own.
- Unexpected expenses was 20 until 2026-12-30. TUR 2014 has a break flag since N3, so it
  no longer counts as a jump without one.

## 11. Corrections after an audit of the saved files (2026-12-30)

Nothing was downloaded: the files were rebuilt from the same raw data. No value, tier or
flag on the map changed.

**A1. The OECD is not an independent source for Slovakia and Hungary.** For both it uses
EU-SILC, the survey Eurostat uses (V1). Agreement shows that the figures were calculated
in a similar way, not that the survey is right. Corrected in R3, N4, N5 and the README.
The OECD's range for Slovakia was also wrong: 0.933-0.969 for survey years 2015-2024, not
0.95-0.97.

**A2. The OECD database covers Bulgaria, Croatia and Romania.** `load_oecd.py` kept only
OECD members, so these three were missing from the comparison although the download had
them. They are now in `oecd_ratio.csv` and the checks. They are never on the map as OECD
values: Eurostat covers them.

| | Before | Now |
|---|---|---|
| Countries with both sources | 27 | 30 |
| Country-years | 458 | 512 |
| Year shift: shifted / unshifted difference | 0.0089 / 0.0135 | 0.0086 / 0.0136 |
| Rank change, 90th percentile / largest | 4 / 14 places | 4.8 / 16 places |
| One-year spikes the outlier rule can test (of 328) | 213 | 239 |

- The rule still finds only Slovakia 2023.
- **BGR 2008**: the OECD shows the same dip (0.865, 0.823, 0.880 for survey years
  2007-2009; Eurostat 0.860, 0.816, 0.863).
- **HRV 2013**: the OECD shows a much smaller dip (0.901, 0.896, 0.914 for 2012-2014;
  Eurostat 0.898, 0.873, 0.901). The gap is 0.018 from the usual distance, under the
  limit of 0.025, so it is not flagged.
- Which survey the OECD uses for these three was not looked up
  (`decisions.OECD_SURVEY_NOT_CHECKED`). They are a separate group in the README's table,
  and the 84% on the page does not include them.

**A3. "5-35% higher" was wrong for income levels** (E2). Over 442 pairs in the same
currency (OECD members), the OECD median is 4.3% to 19.6% higher in 9 cases out of 10.
The full range is -4.5% (GBR 2007) to +36.0% (TUR 2015). It is lower than Eurostat's for
GBR in 2006-2008 and 2017-2018 and for DEU in 2020. Levels still cannot be mixed.

**A4. Australia's tier is less certain than the README said.** It is 0.0387 below the
0.90 line, and the 90th-percentile four-year change is 0.0388. The old sentence used the
figure without breaks (0.0377), while the table above it uses all pairs.
`probe_year_mixing.py` now uses all pairs too.

**A5. Bulgaria 2005 removed from two layers** (unexpected expenses 76.8, making ends meet
71.2). Bulgaria's EU-SILC starts in 2006, so by the project's own rule these values
should have been dropped, but `SILC_FIRST_YEAR` had no entry for Bulgaria. Both were
identical to 2006 and had no flag.
- Open: North Macedonia's poverty, unexpected-expenses and ends-meet layers start in 2010,
  two years before its income data. The saved files do not show which survey 2010 and 2011
  come from. Left as they are.

**A6. Mexico: a large move without a flag** (open). The ratio goes from 0.685 (income year
2016) to 0.735 (2018) and crosses the 0.73 line. The OECD marks no break, and the saved
files do not show whether the change is real. Not flagged.
