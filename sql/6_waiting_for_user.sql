-- What if the team has to stop and ask the user for more details?
SELECT
    handoffs > 0 AS passed_on,
    hours_waiting_for_user IS NOT NULL AS waited_for_user,
    count(*) AS tickets,
    round(100 * avg(late::INT), 1) AS late_pct
FROM tickets
GROUP BY 1, 2
ORDER BY 1, 2
