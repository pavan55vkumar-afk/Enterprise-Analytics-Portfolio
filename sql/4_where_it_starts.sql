-- Which team has the ticket when it is first passed on?
SELECT
    coalesce(first_team, 'Not recorded') AS team,
    count(*) AS tickets,
    count(*) FILTER (handoffs > 0) AS passed_on,
    round(100.0 * count(*) FILTER (handoffs > 0) / sum(count(*) FILTER (handoffs > 0)) OVER (), 1) AS share_of_handoffs_pct,
    median(hours_to_first_handoff) AS usual_hours_before_first_handoff
FROM tickets
GROUP BY 1
ORDER BY passed_on DESC
