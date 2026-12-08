-- 04_class_change_2019_2024.sql
-- Per-class change: 2019 to 2020 (COVID-era dip), 2019 to 2024, 2020 to 2024.
-- Dialect: DuckDB (also runs in PostgreSQL if the table is loaded first).
-- Run from the project root:  duckdb -c ".read sql/04_class_change_2019_2024.sql"
-- Grain: National rows, All ages, All sexes only.
WITH raw AS (
    SELECT * FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
),
piv AS (
    SELECT
        antibiotic_class,
        MAX(CASE WHEN year = 2019 THEN rate END) AS rate_2019,
        MAX(CASE WHEN year = 2020 THEN rate END) AS rate_2020,
        MAX(CASE WHEN year = 2024 THEN rate END) AS rate_2024
    FROM raw
    WHERE location = 'National'
      AND age = 'All ages'
      AND sex = 'All Sexes (total)'
    GROUP BY antibiotic_class
)
SELECT
    antibiotic_class,
    rate_2019,
    rate_2020,
    rate_2024,
    ROUND(100.0 * (rate_2020 / rate_2019 - 1), 1) AS pct_2019_to_2020,
    ROUND(100.0 * (rate_2024 / rate_2019 - 1), 1) AS pct_2019_to_2024,
    ROUND(100.0 * (rate_2024 / rate_2020 - 1), 1) AS pct_2020_to_2024
FROM piv
ORDER BY pct_2019_to_2024;
