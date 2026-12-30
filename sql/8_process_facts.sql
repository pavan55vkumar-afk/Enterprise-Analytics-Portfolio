-- The figures written on the process map and in the requirements.
SELECT
    round(100 * avg((symptom = 'Unknown')::INT), 1) AS no_symptom_pct,
    round(100 * avg((handoffs > 0)::INT), 1) AS passed_on_pct,
    round(100 * avg((handoffs > 1)::INT), 1) AS passed_on_twice_pct,
    count(hours_waiting_for_user) AS waited_for_user,
    round(100.0 * count(hours_waiting_for_user) / count(*), 1) AS waited_for_user_pct,
    round(median(hours_waiting_for_user), 1) AS usual_hours_waiting,
    round(100 * sum(hours_waiting_for_user) / sum(hours_to_fix), 1) AS waiting_share_of_time_pct,
    round(100 * avg(late::INT) FILTER (hours_waiting_for_user IS NOT NULL), 1) AS late_pct_waited,
    round(100 * avg(late::INT) FILTER (hours_waiting_for_user IS NULL), 1) AS late_pct_did_not_wait,
    round(100 * avg(late::INT) FILTER (handoffs > 1), 1) AS late_pct_passed_on_twice
FROM tickets
