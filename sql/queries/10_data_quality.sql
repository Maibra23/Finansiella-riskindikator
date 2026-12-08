-- Question: is the panel complete, with one row per municipality and year and no missing values?
-- SQL: aggregate checks; every column in the result should read 0 except the counts.
SELECT count(*)                                           AS rows,
       count(DISTINCT municipality_code)                  AS municipalities,
       count(DISTINCT year)                               AS years,
       count(*) - count(DISTINCT (municipality_code, year)) AS duplicate_rows,
       count(*) FILTER (WHERE debt_per_capita IS NULL
                         OR unemployment IS NULL
                         OR dependency_ratio IS NULL
                         OR population_growth IS NULL
                         OR tax_base_relative IS NULL)  AS rows_with_missing_values
FROM base_data;
