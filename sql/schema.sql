-- KRI database schema for DuckDB.
-- Run from the repository root:  duckdb data/kri.duckdb < sql/schema.sql
-- or:                            python sql/build_database.py
-- The Parquet files in data/processed are the single source of truth; the
-- database is a rebuildable copy, so it is git-ignored.

CREATE OR REPLACE TABLE base_data AS
SELECT * FROM read_parquet('data/processed/kri_base_data.parquet');

CREATE OR REPLACE TABLE results AS
SELECT * FROM read_parquet('data/processed/kri_results.parquet');

CREATE OR REPLACE TABLE sensitivity AS
SELECT * FROM read_parquet('data/processed/kri_sensitivity.parquet');

-- One row per municipality: names live once here instead of in every table.
CREATE OR REPLACE TABLE municipality AS
SELECT DISTINCT municipality_code, municipality_name
FROM results;

-- Long format of the five factor contributions, used by decomposition queries.
CREATE OR REPLACE VIEW contribution_long AS
SELECT municipality_code, year, factor, contribution
FROM results
UNPIVOT (contribution FOR factor IN (
    contribution_debt         AS 'debt',
    contribution_unemployment AS 'unemployment',
    contribution_dependency   AS 'dependency',
    contribution_population   AS 'population',
    contribution_tax_base     AS 'tax_base'
));

-- Published result joined with its sensitivity interval: the main view
-- most questions start from.
CREATE OR REPLACE VIEW kommun_year AS
SELECT r.municipality_code, r.municipality_name, r.year,
       r.kri_score, r.rank, r.risk_class,
       r.debt_per_capita, r.unemployment, r.dependency_ratio,
       r.population_growth, r.tax_base_relative,
       s.rank_p05, s.rank_median, s.rank_p95,
       s.class_stability, s.modal_class, s.is_robust
FROM results r
LEFT JOIN sensitivity s USING (municipality_code, year);
