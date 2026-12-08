-- Question: which municipalities moved most between the first and last year?
-- SQL: conditional aggregation (pivot by hand) and ABS on the difference.
-- README: Malmö went from rank 243 to 51 and Jokkmokk from 78 to 248.
WITH span AS (
    SELECT municipality_name,
           max(rank) FILTER (WHERE year = (SELECT min(year) FROM results)) AS rank_first,
           max(rank) FILTER (WHERE year = (SELECT max(year) FROM results)) AS rank_last
    FROM results
    GROUP BY municipality_name
)
SELECT municipality_name, rank_first, rank_last,
       rank_first - rank_last AS places_towards_higher_risk
FROM span
ORDER BY abs(rank_first - rank_last) DESC
LIMIT 15;
