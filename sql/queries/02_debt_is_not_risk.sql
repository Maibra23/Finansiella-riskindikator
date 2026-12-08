-- Question: do the ten most indebted municipalities also carry the highest risk?
-- SQL: CTE, window function for the debt rank, QUALIFY to keep the top ten.
-- README: Sweden's ten most indebted municipalities rank anywhere from 6th to 245th.
WITH latest AS (
    SELECT * FROM results WHERE year = (SELECT max(year) FROM results)
)
SELECT municipality_name,
       round(debt_per_capita)                                  AS debt_per_capita_sek,
       RANK() OVER (ORDER BY debt_per_capita DESC)             AS debt_rank,
       rank                                                     AS risk_rank,
       risk_class
FROM latest
QUALIFY debt_rank <= 10
ORDER BY debt_rank;
