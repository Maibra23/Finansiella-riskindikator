-- Question: what is each municipality's risk rank in each year?
-- SQL: window function RANK() OVER (PARTITION BY ... ORDER BY ...).
-- Check: the rank computed here must equal the published rank column.
SELECT municipality_code,
       municipality_name,
       year,
       kri_score,
       RANK() OVER (PARTITION BY year ORDER BY kri_score DESC) AS rank_sql,
       rank AS rank_published
FROM results
ORDER BY year, rank_sql;
