# Data dictionary and quality contract

The input files are UTF-8 CSV, one header row, exact columns in the order shown. Empty fields are rejected. IDs are opaque, non-empty unique strings; avoid personal identifiers. Dates are ISO 8601 calendar dates (YYYY-MM-DD). Whitespace is stripped from input fields before validation.

| File | Grain | Columns | Constraints |
| --- | --- | --- | --- |
| users.csv | One signup per user | user_id, signup_date, channel, product | unique user_id; non-empty channel and product |
| kyc.csv | One approved KYC per user (omit not-approved users) | user_id, approved_date | unique user_id; existing user; approval on or after signup |
| transactions.csv | One transaction attempt | transaction_id, user_id, transaction_date, status, amount_paise | unique transaction_id; existing user; date on/after signup; status success or failed; integer amount 1–10,000,000,000 paise |

A successful transaction requires an approved KYC on or before its transaction date. A failed transaction does not require KYC. These are proposed demo rules, not confirmed official product policy. Refunds and reversals are unsupported and must be specified by the source owner before adding them.

## Output marts

- **segment_kpis.csv**: one row per signup cohort Monday, acquisition channel and product. Additive measures: signups, eligible14, kyc14 (mature only), activated14 (mature only), successful_txns, failed_txns and volume_paise.
- **retention.csv**: one row per signup cohort Monday, acquisition channel, product and fully observed week-relative-to-signup, with eligible and active counts. Missing combination means no eligible observation; never fill it with 0% retention.
- **quality_report.json**: simulation/authorized source flag, exclusive cutoff, start date, input record counts and model violation counts.
- **dashboard/data.js**: exact aggregate mart payload and metadata for browser filters without exposing raw IDs.

## Checks and edge handling

The ingestion layer rejects broken headers, missing fields, invalid dates or amounts, duplicates, unsupported statuses and orphan foreign keys. SQL checks prohibit impossible chronology and assert monotonic funnel and valid retention counts. The dashboard handles zero denominators and empty result sets. Inputs outside the reporting window are retained for integrity validation but excluded from metrics as appropriate. Rebuilds replace the exported snapshots, not append duplicates.

## Use of real data

Keep identifiers and raw extracts private. For any external report, obtain authorization and adopt small-cell suppression/disclosure policy. Confirm treatment of retries, multiple signups, event ordering, KYC statuses, reversals and currency before mapping official data. No real records are included in this project.
