-- How many fewer late tickets if some hand-offs, or some waits, were avoided?
-- Uses the gaps from the two fair comparisons (files 3 and 7). These are upper estimates.
-- Don't add the two columns together: 3,670 tickets were both passed on and left waiting.
SELECT
    share AS avoided_pct,
    round(count(*) FILTER (handoffs > 0) * share / 100.0 * (53.8 - 34.8) / 100)::INT AS fewer_late_if_handoffs_avoided,
    round(count(hours_waiting_for_user) * share / 100.0 * (70.3 - 36.5) / 100)::INT AS fewer_late_if_waits_avoided,
    count(*) FILTER (late) AS late_now
FROM tickets, (VALUES (10), (25), (50)) AS s(share)
GROUP BY share
ORDER BY share
