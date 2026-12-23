# typical-vs-average-income

Portfolio project (junior data analyst): median ÷ mean equivalised
disposable income ("the typical person has X% of the average") across
European and OECD countries, as a Plotly choropleth. Replaces
food-housing-spending-share as the main portfolio piece and copies its
structure and deploy setup.

## Decisions (2026-10-19)

- **Headline:** median/mean income ratio. Not deprivation, not WID.
- **Default source: Eurostat `ilc_di03` only.** Never blend or average
  Eurostat with OECD in one series (different equivalence scales, year
  labels off by one).
- **OECD IDD (`DSD_WISE_IDD@DF_IDD`) = extension layer**, only for OECD
  members with no Eurostat income data. OECD years shifted +1 to the
  EU-SILC survey year. Every OECD value has `source = OECD` so the map can
  hatch it with a note.
- **Secondary layers, Europe only, never the headline:** median income in
  PPS, `ilc_mdsd11`, `ilc_li02`, `ilc_mdes04`, `ilc_mdes09`.
- **WID excluded** from the main dataset (separate file for an optional
  side panel at most).
- **No pre-EU-SILC Eurostat data** (`decisions.SILC_FIRST_YEAR`).
- (2026-10-21) **Snapshot only:** UK/Iceland/Kosovo (Eurostat ended) show
  the OECD value if newer, hatched, else grey (`build_snapshot.py`). History
  is never joined.
- (2026-10-21) `income_year` column for display; layer files start at
  income year 2002. Project flags `break_nso` (TUR 2014, making ends meet)
  and `unexplained_outlier` (SVK 2023, ratio) in `decisions.PROJECT_FLAGS`;
  values and source flags never changed.
- (2026-12-23) **Israel 2011-2022 left out** (`decisions.OECD_EXCLUDED_YEARS`):
  the OECD relabelled them as current definition with unchanged numbers. Remove
  the exclusion only if the OECD confirms they are comparable (DATA_NOTES U2).
- Branch: `main`.
- Turkey is one country among the rest; don't single it out in framing.
- Country scope: same as food-housing-spending-share (EU27, EFTA, UK,
  candidates incl. Kosovo, all 38 OECD members).
- Processed data committed; `data/raw/` gitignored.
- Tooling: Python 3.13, uv + requirements.txt, pandas, requests, plotly,
  kaleido (PNG export). Run with
  `uv run python`, never bare `python`.

Known gotcha: Eurostat uses `EL`/`UK`, ISO uses `GR`/`GB`; WID uses `GR`,
`GB` and `KS` for Kosovo.

## Working agreement

- Steps in order, wait for the user's confirmation between them.
- Never silently fix data. Log issues in DATA_NOTES.md.
- If a decision conflicts with the data, stop and say so.
- Don't build the map until asked. Ask before expanding scope.
- Don't commit until the user has seen the diff/summary.
- User is self-taught: simple, readable pandas. Briefly explain WHY for
  non-obvious decisions so they can defend them in interviews.

## Status

- [x] Source checks (DATA_NOTES.md sections 1-4)
- [x] Data layer: layers, robustness check, suspicious-series checks,
  coverage report (2026-10-19)
- [x] UK/Iceland snapshot, income_year, project flags (2026-10-21)
- [x] Tiers: scheme B (0.73/0.82/0.90), tier_uncertain column (2026-10-21)
- [x] Headline map: `src/build_map.py` -> `site/index.html` (2026-10-21, committed 2026-10-23). Second round: older-data outline, Tiers/Continuous toggle, wording "has X% of the average income", resolution test (kept 50, DATA_NOTES M1).
- [x] Moved 2026-11-12 to https://typical-vs-average-income.oganbayril.com (Cloudflare A record, DNS only; vps-infra
  `add-site --replace-host typical-vs-average-income.duckdns.org`, same Caddy name and log; the DuckDNS host is retired).
- [x] Deployed 2026-10-24 at typical-vs-average-income.duckdns.org (Hetzner VPS,
  `/srv/typical-vs-average-income`, Caddy file via vps-infra `add-site` run from
  `/root/vps-infra` (not on the server PATH), template `deploy/typical-vs-average-income.caddy`).
  deploy/PLAN.md is local only (`.git/info/exclude`). Server records: vps-infra inventory/runbook.
  To update: rebuild, `uv run pytest`, `bash deploy/upload.sh` (see the last entry); no reload.
- [x] 2026-12-11: restyled to match oganbayril.com (`src/plotly_theme.py`, self-hosted
  Inter/Fraunces in `site/fonts/`, `font-src 'self'`); all colours from `src/data_palette.py`
  (shared across portfolio repos, copy it unchanged; every tier and no-data >= 3:1 against land
  and page, `check()`); paper ring under the "tier may differ" circles. Deployed the same day.
- [x] 2026-12-23: code review and follow-ups, all deployed. Four map bugs fixed; map outlines
  self-hosted (`site/topo/`, no third-party requests left); pipeline guards
  (`decisions.OECD_EXTENSION`, `OECD_EXCLUDED_YEARS`); OECD data refresh (DATA_NOTES section 8);
  52 tests in `tests/` (rules, data, built page in a browser); JS/CSS moved to `src/page/`;
  latest values as an HTML table; Plotly's geo bundle (`src/page/plotly-geo.min.js`, must match
  Python's plotly version, the build checks it).
- [x] 2026-12-23: uploads use the limited `typical-vs-average` account, never root:
  `bash deploy/upload.sh` (`--check` only lists differences). Set up once with
  `deploy/setup_upload_account.sh`; same scripts as food-housing-spending-share.
- [x] 2026-12-23: when zoomed in, the wheel and pinch now zoom towards the cursor (the uncertain-tier
  circles had shifted the measured position); checked in Edge and Firefox. 53 tests. GitHub Actions
  runs the rule and data tests on every push (`.github/workflows/tests.yml`); browser tests stay local.

Pipeline: `load_eurostat.py` -> `load_oecd.py` -> `build_headline.py` ->
`check_robustness.py` -> `build_snapshot.py` -> `report_coverage.py` ->
`build_map.py` (all in
`src/`). The page's JavaScript and CSS are in `src/page/`; rebuild after changing
them. Tests: `uv run pytest`.
