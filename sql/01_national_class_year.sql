-- 01_national_class_year.sql
-- National antibiotic classes by year, with share of All classes.
-- Dialect: DuckDB (also runs in PostgreSQL if the table is loaded first).
-- Run from the project root:  duckdb -c ".read sql/01_national_class_year.sql"
-- Source: data/arpsp_iqvia_antibiotic_use.csv (CDC ARPSP IQVIA Antibiotic Use).
-- Grain: National rows, All ages, All sexes only. Never add National and
-- State rows together, and never add rates across age or sex groups.
WITH raw AS (
    SELECT * FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
),
nat AS (
    SELECT antibiotic_class, year, rate
    FROM raw
    WHERE location = 'National'
      AND age = 'All ages'
      AND sex = 'All Sexes (total)'
),
totals AS (
    SELECT year, rate AS total_rate
    FROM nat
    WHERE antibiotic_class = 'All classes'
)
SELECT
    n.antibiotic_class,
    n.year,
    n.rate AS prescriptions_per_1000,
    t.total_rate AS all_classes_rate,
    ROUND(100.0 * n.rate / t.total_rate, 1) AS share_pct
FROM nat n
JOIN totals t USING (year)
ORDER BY n.year, n.rate DESC;
