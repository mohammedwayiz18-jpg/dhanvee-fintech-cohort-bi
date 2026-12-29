# Executive findings | Dhanvee Fintech Cohort BI
**Bounty #106 | Gowhar Jahan | Synthetic demonstration only**

**Scope:** simulated milestone, 21 Dec 2026–21 Mar 2027; exclusive cutoff 22 Mar 2027. 3,200 fictional signup users, 2,368 KYC approvals, 11,759 transaction attempts. These are not Dhanvee outcomes.

## Results from the demonstration

| KPI | Calculated result |
| --- | ---: |
| All signup users | 3,200 |
| Fully observed 14-day signup users | 2,758 |
| KYC within 14 days | 2,114 / 2,758 (76.6%) |
| First successful transaction within 14 days | 1,438 / 2,758 (52.1%) |
| KYC-to-activation | 1,438 / 2,114 (68.0%) |
| Successful transactions | 10,906 / 11,759 (92.7%) |
| Gross success volume | INR 55,278,552 |
| Week 1 activity | 1,277 / 2,758 (46.3%) |
| Week 8 activity | 119 / 1,008 (11.8%) |

## Insights and recommended next steps (hypotheses only)

1. **First-payment activation is the main funnel loss:** 676 verified users do not activate within 14 days, versus 644 lost before KYC. Test post-KYC payment guidance and reminders; track eligible-user activation, transaction failure and complaints.
2. **Channel mix matters in the demo:** Referral activation 62.4% (404/647) versus Paid 43.0% (349/812), a 19.5 percentage-point difference before rounding. Paid KYC 61.9% vs Referral 91.8%. Investigate acquisition mix and KYC friction with authorized real data before changing channel allocation.
3. **Repeat engagement is a follow-up opportunity:** Week 1 activity 46.3% versus Week 8 activity 11.8%; denominators differ because newer cohorts have shorter observation periods. Compare same-cohort age profiles and test re-engagement; do not infer causal churn from the cross-cohort difference.

## Delivery and assurance
Python + SQLite SQL pipeline, notebook, interactive KPI dashboard, aggregate CSV exports, data quality audit, and CI configuration. 25 Python tests and 7 JS tests passed; all 5 demo quality counters zero. 442 immature signups excluded from 14-day rates. Week-level maturity avoids treating unavailable observations as inactivity.

**Submission readiness:** demo is ready to review; real-data findings, official repository integration, reviewer-accessible link and accepted PR/dossier remain pending. The dataset uses fictional probabilities and amounts, so no business or financial decision should rely on these results.
