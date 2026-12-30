-- The same fair comparison as file 3, for tickets that waited for the user.
WITH groups AS (
    SELECT
        category, subcategory, priority, date_trunc('month', opened_at) AS month,
        count(hours_waiting_for_user) AS waited,
        avg(late::INT) FILTER (hours_waiting_for_user IS NOT NULL) AS late_waited,
        avg(late::INT) FILTER (hours_waiting_for_user IS NULL) AS late_did_not
    FROM tickets
    GROUP BY ALL
    HAVING waited > 0 AND waited < count(*)
)
SELECT
    sum(waited)::INT AS tickets_compared,
    round(100 * sum(late_did_not * waited) / sum(waited), 2) AS late_pct_did_not_wait,
    round(100 * sum(late_waited * waited) / sum(waited), 2) AS late_pct_waited
FROM groups
