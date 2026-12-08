-- Question: where is the published rank least certain?
-- SQL: arithmetic on joined columns, ORDER BY with LIMIT.
-- README: Kiruna, published at rank 205, could sit anywhere from 160 to 242.
SELECT municipality_name, rank, rank_p05, rank_p95,
       rank_p95 - rank_p05            AS interval_width,
       risk_class, modal_class,
       round(class_stability, 2)      AS class_stability
FROM kommun_year
WHERE year = (SELECT max(year) FROM results)
ORDER BY interval_width DESC
LIMIT 15;
