-- The raw log has one row for every update to a ticket. This turns it into one row per ticket.
WITH log AS (
    SELECT *, row_number() OVER () AS line
    FROM read_csv(getvariable('raw_file'), all_varchar = true, nullstr = '?')
),
updates AS (
    SELECT
        number AS ticket_id,
        strptime(opened_at, '%d/%m/%Y %H:%M') AS opened_at,
        strptime(sys_updated_at, '%d/%m/%Y %H:%M') AS updated_at,
        category, subcategory, u_symptom AS symptom, priority, assignment_group AS team,
        reassignment_count::INT AS handoffs,
        made_sla = 'false' AS late,
        incident_state AS state,
        coalesce(strptime(resolved_at, '%d/%m/%Y %H:%M'), strptime(closed_at, '%d/%m/%Y %H:%M')) AS fixed_at,
        row_number() OVER (PARTITION BY number ORDER BY sys_mod_count::INT, line) AS step
    FROM log
),
timed AS (  -- how long the ticket stayed as each update left it, stopping when it was fixed
    SELECT *, greatest(0, date_diff('minute', updated_at,
        least(coalesce(lead(updated_at) OVER (PARTITION BY ticket_id ORDER BY step), fixed_at), fixed_at))) AS minutes
    FROM updates
)
SELECT
    ticket_id,
    any_value(opened_at) AS opened_at,
    -- type and symptom as first logged, because that is all the front line knows
    coalesce(arg_min(category, step), 'Unknown') AS category,
    coalesce(arg_min(subcategory, step), 'Unknown') AS subcategory,
    coalesce(arg_min(symptom, step), 'Unknown') AS symptom,
    arg_max(priority, step) AS priority,
    arg_min(team, step) AS first_team,
    arg_max(team, step) AS final_team,
    arg_max(handoffs, step) AS handoffs,
    arg_max(late, step) AS late,
    round(date_diff('minute', any_value(opened_at), min(updated_at) FILTER (handoffs > 0)) / 60.0, 1) AS hours_to_first_handoff,
    round(greatest(0, date_diff('minute', any_value(opened_at), any_value(fixed_at))) / 60.0, 1) AS hours_to_fix,
    -- empty if the ticket never waited for the user to reply
    round(sum(minutes) FILTER (state = 'Awaiting User Info') / 60.0, 1) AS hours_waiting_for_user
FROM timed
GROUP BY ticket_id
ORDER BY ticket_id
