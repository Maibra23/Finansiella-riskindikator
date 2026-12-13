-- Question: is municipal risk structural or cyclical?
-- SQL: self join on year + 1, corr() on ranks (Spearman, since ranks have no ties).
-- README: rank correlation between consecutive years averages 0.97.
WITH pairs AS (
    SELECT a.year AS year_from,
           corr(a.rank, b.rank) AS rank_correlation
    FROM results a
    JOIN results b
      ON b.municipality_code = a.municipality_code
     AND b.year = a.year + 1
    GROUP BY a.year
)
SELECT year_from, year_from + 1 AS year_to, rank_correlation,
       avg(rank_correlation) OVER () AS mean_consecutive
FROM pairs
ORDER BY year_from;
