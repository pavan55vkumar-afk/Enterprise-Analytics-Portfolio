-- Tickets that get passed on may simply be harder. So compare them only with tickets of the
-- same type, priority and month, then average the groups by how many passed-on tickets each has.
WITH groups AS (
    SELECT
        category, subcategory, priority, date_trunc('month', opened_at) AS month,
        count(*) FILTER (handoffs > 0) AS passed_on,
        avg(late::INT) FILTER (handoffs > 0) AS late_passed_on,
        avg(late::INT) FILTER (handoffs = 0) AS late_kept
    FROM tickets
    GROUP BY ALL
    HAVING passed_on > 0 AND count(*) FILTER (handoffs = 0) > 0
)
SELECT
    sum(passed_on)::INT AS tickets_compared,
    round(100 * sum(late_kept * passed_on) / sum(passed_on), 1) AS late_pct_kept,
    round(100 * sum(late_passed_on * passed_on) / sum(passed_on), 1) AS late_pct_passed_on
FROM groups
