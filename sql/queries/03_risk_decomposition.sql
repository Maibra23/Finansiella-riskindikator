-- Question: what drives one municipality's risk score?
-- SQL: query on the UNPIVOT view contribution_long, joined to names.
-- Change the names in the IN list to decompose other municipalities.
SELECT m.municipality_name,
       c.factor,
       round(c.contribution, 2)                                         AS contribution,
       round(sum(c.contribution) OVER (PARTITION BY c.municipality_code), 2) AS kri_total
FROM contribution_long c
JOIN municipality m USING (municipality_code)
WHERE c.year = (SELECT max(year) FROM results)
  AND m.municipality_name IN ('Eskilstuna', 'Nykvarn')
ORDER BY m.municipality_name, c.contribution DESC;
