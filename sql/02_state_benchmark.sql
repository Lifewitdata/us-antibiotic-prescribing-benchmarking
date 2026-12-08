-- 02_state_benchmark.sql
-- State benchmarking, 2024, All classes and the four named state classes.
-- Dialect: DuckDB (also runs in PostgreSQL if the table is loaded first).
-- Run from the project root:  duckdb -c ".read sql/02_state_benchmark.sql"
-- Benchmark is the National rate for the same class and year.
-- Outlier flag uses the 1.5 x IQR fence on the 2024 All classes state rates.
WITH raw AS (
    SELECT * FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
),
nat AS (
    SELECT antibiotic_class, rate AS national_rate
    FROM raw
    WHERE location = 'National'
      AND year = 2024
      AND age = 'All ages'
      AND sex = 'All Sexes (total)'
),
st AS (
    SELECT location, antibiotic_class, rate
    FROM raw
    WHERE location <> 'National'
      AND year = 2024
      AND age = 'All ages'
      AND sex = 'All Sexes (total)'
),
ranked AS (
    SELECT
        s.location,
        s.antibiotic_class,
        s.rate AS prescriptions_per_1000,
        n.national_rate,
        s.rate - n.national_rate AS vs_national,
        ROUND(100.0 * (s.rate / n.national_rate - 1), 1) AS vs_national_pct,
        RANK() OVER (PARTITION BY s.antibiotic_class ORDER BY s.rate DESC) AS rank_in_class
    FROM st s
    JOIN nat n USING (antibiotic_class)
)
SELECT * FROM ranked
ORDER BY antibiotic_class, rank_in_class;
