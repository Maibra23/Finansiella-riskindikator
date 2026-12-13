-- Question: how many published risk classes survive changes to the weights?
-- SQL: join of results and sensitivity, CASE and FILTER aggregates.
-- README (2024): 235 robust, 55 gränsfall, published class equals the most frequent class for 288 of 290.
SELECT year,
       count(*)                                               AS municipalities,
       count(*) FILTER (WHERE is_robust)                      AS robust,
       count(*) FILTER (WHERE NOT is_robust)                  AS boundary_cases,
       count(*) FILTER (WHERE modal_class = risk_class)       AS published_equals_modal,
       round(avg(rank_p95 - rank_p05), 1)                     AS mean_rank_interval_width
FROM kommun_year
GROUP BY year
ORDER BY year DESC;
