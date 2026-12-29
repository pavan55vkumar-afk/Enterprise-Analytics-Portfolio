-- Does a ticket get later each time it is passed on?
SELECT
    least(handoffs, 5) AS handoffs,
    count(*) AS tickets,
    round(100 * avg(late::INT), 1) AS late_pct
FROM tickets
GROUP BY 1
ORDER BY 1
