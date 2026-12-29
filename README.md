# Dhanvee Fintech Cohort | Analytics & Cohort BI Pipeline
## 🚀 Live Interactive Dashboard

[![Live Dashboard](https://img.shields.io/badge/Live-Dashboard-00C853?style=for-the-badge&logo=github)](https://mohammedwayiz18-jpg.github.io/dhanvee-fintech-cohort-bi/)

Explore the interactive fintech analytics dashboard featuring
customer acquisition, KYC conversion, payment performance,
cohort retention, and segmented business intelligence.

The demonstration uses synthetic data.
**Bounty #106 · Cohort 1 · 21 Dec 2026–21 Mar 2027 · Prepared by Gowhar Jahan**

> **DEMO / SYNTHETIC DATA.** The official GitHub repository and dataset are TBD. The included fictional dataset simulates the entire milestone (including future dates); none of the results are actual Dhanvee performance. This is a runnable integration-ready implementation, not an accepted PR or official completed milestone.

## What this delivers

- Modular Python ingestion and strict input validation, plus a relational SQLite SQL model.
- Reproducible synthetic users, KYC and payment transactions (seed 106).
- Auditable SQL marts for an ordered 14-day activation funnel, weekly signup cohorts, W0–W8 retention, acquisition and product segments, payment success and gross INR volume.
- Responsive, filterable static dashboard with CSV export; no analytics dependencies or API keys.
- Executable analysis notebook with saved calculated findings, executive dossier, data dictionary and tests.
- CI pipeline: Python 3.12, Node 22, deterministic demo rebuild.

## Run locally (Windows PowerShell / macOS / Linux)

Open the extracted project folder in VS Code. Run the following from its root using Python 3.10+ (tested on 3.12) and Node 18+ for the optional JavaScript tests.

```powershell
python -m src.generate_demo
python -m src.pipeline --source "synthetic demo"
python -m unittest discover -s tests -v
node --test tests/dashboard.test.js
python -m http.server 8501
```

Open **http://localhost:8501/dashboard/**. To stop the local server, press Ctrl+C. You can also open `dashboard/index.html` directly in a browser: the supplied snapshot is already built.

No pip install is required for the pipeline or dashboard. Jupyter is optional: open `notebooks/cohort_analysis.ipynb` in VS Code or Jupyter and Run All using a Python kernel. The saved outputs come from the included demo CSVs.

## Architecture

```text
Synthetic generator / authorized CSV adapter
                    |
              Contract checks
                    |
        SQLite schema + SQL user metrics
                    |
        segment_kpis       retention
                    |          |
       CSV + quality JSON + dashboard data.js
                    |
      Browser dashboard / notebook / dossier
```

| Path | Purpose |
| --- | --- |
| `src/generate_demo.py` | Deterministic fictional raw CSV generator |
| `src/pipeline.py` | Input contracts, SQL execution, validation and exports |
| `sql/01_schema.sql` | Relational constraints and indexes |
| `sql/02_marts.sql` | User-level funnel and maturity-adjusted cohort marts |
| `data/raw/` | Synthetic input CSVs; no actual user data |
| `data/processed/` | Reconciled KPI, retention and quality outputs |
| `dashboard/` | Standalone static UI, precomputed aggregate snapshot |
| `notebooks/` | Executable analytics notebook with recorded output |
| `docs/` | Executive summary, data definitions, testing evidence, PR template |
| `tests/` | Python and JS regression tests |
| `.github/workflows/` | CI (checks both layers and deterministic rebuild) |

## Metric contract

| Metric | Definition |
| --- | --- |
| Signups | Distinct users with signup at or after start date and before exclusive cutoff |
| 14-day eligibility | Signup date + 14 calendar days <= cutoff |
| 14-day KYC | Eligible users with approved KYC before signup date + 14 days |
| 14-day activation | Eligible users with first successful transaction after/on KYC date and before signup date + 14 days |
| KYC-to-activation rate | Activated eligible users / approved eligible users |
| Week N activity retention | Users with at least one successful transaction in days 7N through 7N+6 since signup / users whose full week elapsed |
| Successful transaction volume | Sum successful payment amounts in integer paise, converted to INR |
| Success rate | Successful transactions / all success + failed transactions for observed signup users |
| Zero denominators | Display unavailable (—); never treat as 0% |

Cohorts use Monday signup weeks. Filters combine using intersection; all rates are ratios of summed counts, not averages of percentages. Each week has its own eligible denominator. Exports are aggregate-only. Gross volume does not measure revenue/profit. Calendar dates cannot establish event order within a single day.

## Verification

**25 Python + 7 JavaScript tests passed** locally (32 total), with no test failures. The 5 model-level quality counters were zero on demo inputs. CI configuration is included but has not run in the official repository.

```powershell
python -m unittest discover -s tests -v
node --test tests/dashboard.test.js
```

Tests cover duplicate keys, orphan records, bad dates/amounts/status, chronology, exclusive cutoff, day-13/day-14 boundary, exact maturity, failed payment retention, empty and inactive users, deterministic generation and exports, weighted ratios, filter intersections and safe CSV quoting.

## Integrate when official access arrives

1. Read the official repository contribution rules, data schema, privacy policy, and accepted metric definitions; do not overwrite existing code.
2. Create an adapter to the contract in `docs/DATA_DICTIONARY.md`. Map official statuses, event timestamps/timezone, user keys and products; resolve duplicates and refunds/reversals according to official rules. Official data must replace demo inputs only in an approved local/private workspace.
3. Re-run against authorized CSVs and a real exclusive cutoff (do not use a future cutoff for actual data):

```powershell
python -m src.pipeline --input private/official_csv --output private/processed --dashboard private/dashboard --start 2026-12-21 --cutoff YYYY-MM-DD --source "authorized cohort data"
```

Copy the dashboard's UI files into that private dashboard directory; use the new data.js there. Update the notebook and executive summary with verified figures only. Confirm approved public sharing before publishing any aggregates, especially small cells. Do not commit private source inputs or outputs. Reconcile official totals with the repository's reference metrics.

4. Create a branch such as `feat/cohort-bi-pipeline` on the official repository or authorized fork. Incorporate relevant files, run tests, commit changes with clear messages, push, and open a PR targeting the maintainers' requested branch. Follow `docs/PR_TEMPLATE.md`. This project includes no official remote URL because the bounty says TBD.
5. Publish the synthetic dashboard only to a reviewer-accessible static host once approved (e.g., GitHub Pages); the entire `dashboard/` directory is deployable as-is. If using a personal public GitHub repo, enable Pages from Actions and run the supplied manually-triggered workflow. Do not publish actual data without approval. Check the URL in a signed-out browser.
6. Submit the real PR URL, approved dashboard URL and concise verified findings. An accepted PR or analytics dossier must be confirmed by the program. Do not claim award/acceptance before confirmation.

## Known limitations

This implementation is a date-grain demo contract with only approved KYC, successful/failed transactions and positive amounts in INR. It does not model KYC re-tries, timestamps, reversals, foreign currency, identity resolution, production incremental scheduling, or official event-schema differences. SQLite and static aggregates are appropriate for the demonstrator. Adapt semantics and disclosure controls to the authorized source before production use.
