-- All dates are calendar dates; cutoff is exclusive. Monday-based cohort weeks.
-- A 14-day signup funnel includes days 0-13 and uses only fully observed users.
CREATE VIEW user_metrics AS
WITH base AS (
 SELECT u.*, date(u.signup_date, '-' || ((CAST(strftime('%w',u.signup_date) AS INTEGER)+6)%7) || ' days') AS cohort_week,
        c.cutoff_date, k.approved_date
 FROM users u CROSS JOIN config c
 LEFT JOIN kyc k ON k.user_id=u.user_id AND k.approved_date<c.cutoff_date
 WHERE u.signup_date>=c.start_date AND u.signup_date<c.cutoff_date
), tx AS (
 SELECT b.user_id,
        SUM(CASE WHEN t.status='success' THEN 1 ELSE 0 END) AS successful_txns,
        SUM(CASE WHEN t.status='failed' THEN 1 ELSE 0 END) AS failed_txns,
        SUM(CASE WHEN t.status='success' THEN t.amount_paise ELSE 0 END) AS volume_paise,
        MIN(CASE WHEN t.status='success' AND t.transaction_date>=b.approved_date THEN t.transaction_date END) AS first_success
 FROM base b LEFT JOIN transactions t ON t.user_id=b.user_id AND t.transaction_date<b.cutoff_date
 GROUP BY b.user_id
)
SELECT b.user_id,b.signup_date,b.cohort_week,b.channel,b.product,
       CASE WHEN date(b.signup_date,'+14 days')<=b.cutoff_date THEN 1 ELSE 0 END AS mature14,
       CASE WHEN b.approved_date<date(b.signup_date,'+14 days') THEN 1 ELSE 0 END AS kyc14,
       CASE WHEN tx.first_success<date(b.signup_date,'+14 days') THEN 1 ELSE 0 END AS activated14,
       tx.successful_txns,tx.failed_txns,tx.volume_paise
FROM base b JOIN tx ON tx.user_id=b.user_id;

CREATE VIEW segment_kpis AS
SELECT cohort_week,channel,product, COUNT(*) AS signups,
 SUM(mature14) AS eligible14,
 SUM(CASE WHEN mature14=1 THEN kyc14 ELSE 0 END) AS kyc14,
 SUM(CASE WHEN mature14=1 THEN activated14 ELSE 0 END) AS activated14,
 SUM(successful_txns) AS successful_txns, SUM(failed_txns) AS failed_txns,
 SUM(volume_paise) AS volume_paise
FROM user_metrics GROUP BY cohort_week,channel,product;

-- Each retention denominator includes users with the full 7-day interval observed.
-- Weeks are relative to each user's signup date; activity = >=1 successful transaction.
CREATE VIEW retention AS
WITH RECURSIVE weeks(week) AS (SELECT 0 UNION ALL SELECT week+1 FROM weeks WHERE week<8),
eligible AS (
 SELECT m.user_id,m.cohort_week,m.channel,m.product,w.week,
        date(m.signup_date,'+' || (w.week*7) || ' days') AS week_start,
        date(m.signup_date,'+' || ((w.week+1)*7) || ' days') AS week_end
 FROM user_metrics m CROSS JOIN weeks w CROSS JOIN config c
 WHERE date(m.signup_date,'+' || ((w.week+1)*7) || ' days')<=c.cutoff_date
), flags AS (
 SELECT e.*, CASE WHEN EXISTS (
 SELECT 1 FROM transactions t WHERE t.user_id=e.user_id AND t.status='success'
 AND t.transaction_date>=e.week_start AND t.transaction_date<e.week_end
 ) THEN 1 ELSE 0 END AS active
 FROM eligible e
)
SELECT cohort_week,channel,product,week,COUNT(*) AS eligible,SUM(active) AS active
FROM flags GROUP BY cohort_week,channel,product,week;
