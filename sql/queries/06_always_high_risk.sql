-- Question: which municipalities have been classified high risk in every year?
-- SQL: GROUP BY with HAVING and a FILTER clause on the aggregate.
-- README: 28 municipalities have been Hög risk every year since 2010.
SELECT municipality_name,
       count(*)                                    AS years,
       count(*) FILTER (WHERE risk_class = 'Hög')  AS years_high,
       min(rank)                                   AS best_rank,
       max(rank)                                   AS worst_rank
FROM results
GROUP BY municipality_name
HAVING count(*) FILTER (WHERE risk_class = 'Hög') = count(*)
ORDER BY best_rank;
