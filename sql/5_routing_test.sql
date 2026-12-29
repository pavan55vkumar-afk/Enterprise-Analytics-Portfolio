-- The obvious fix: send each kind of ticket straight to the team that usually ends up with it.
-- Learn the usual team from March and April, then test it on May.
WITH busiest AS (
    SELECT first_team FROM tickets WHERE first_team IS NOT NULL GROUP BY 1 ORDER BY count(*) DESC LIMIT 1
),
own AS (
    SELECT *, final_team <> first_team AS needed_another_team
    FROM tickets SEMI JOIN busiest USING (first_team)
),
counts AS (
    SELECT category, subcategory, symptom, final_team, count(*) AS n
    FROM own WHERE opened_at < DATE '2016-05-01'
    GROUP BY 1, 2, 3, 4
),
seen AS (
    SELECT *, sum(n) OVER (PARTITION BY category, subcategory, symptom) AS total FROM counts
),
rules AS (  -- only trust a rule seen 10 times or more, where one other team took at least 4 in 10
    SELECT category, subcategory, symptom, final_team AS send_to
    FROM seen
    WHERE total >= 10 AND n >= 0.4 * total
    QUALIFY row_number() OVER (PARTITION BY category, subcategory, symptom ORDER BY n DESC, final_team) = 1
),
may AS (
    SELECT own.*, CASE WHEN send_to <> first_team THEN send_to END AS send_to
    FROM own LEFT JOIN rules USING (category, subcategory, symptom)
    WHERE opened_at >= DATE '2016-05-01' AND opened_at < DATE '2016-06-01'
)
SELECT
    count(*) AS tickets,
    count(*) FILTER (needed_another_team) AS needed_another_team,
    count(send_to) AS moved_by_rule,
    count(*) FILTER (send_to = final_team) AS moved_correctly
FROM may
