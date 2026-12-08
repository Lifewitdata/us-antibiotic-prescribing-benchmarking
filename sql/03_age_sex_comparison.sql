-- 03_age_sex_comparison.sql
-- Age and sex comparisons, National rows only.
-- Dialect: DuckDB (also runs in PostgreSQL if the table is loaded first).
-- Run from the project root:  duckdb -c ".read sql/03_age_sex_comparison.sql"
-- Age splits are All Sexes only; sex splits are All ages only. The two
-- cuts are separate populations, so their rates must NOT be added together.
-- Part 1: age, All classes, All Sexes.
SELECT
    'age' AS cut,
    year,
    age AS group_value,
    rate AS prescriptions_per_1000
FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
WHERE location = 'National'
  AND antibiotic_class = 'All classes'
  AND sex = 'All Sexes (total)'
  AND age IN ('0-19', '20+')
ORDER BY year, age;

-- Part 2: sex, All classes, All ages.
SELECT
    'sex' AS cut,
    year,
    sex AS group_value,
    rate AS prescriptions_per_1000
FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
WHERE location = 'National'
  AND antibiotic_class = 'All classes'
  AND age = 'All ages'
  AND sex IN ('Female', 'Male')
ORDER BY year, sex;

-- Part 3: age by class, 2024, All Sexes.
SELECT
    antibiotic_class,
    age AS group_value,
    rate AS prescriptions_per_1000
FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
WHERE location = 'National'
  AND year = 2024
  AND sex = 'All Sexes (total)'
  AND age IN ('0-19', '20+')
ORDER BY antibiotic_class, age;

-- Part 4: sex by class, 2024, All ages.
SELECT
    antibiotic_class,
    sex AS group_value,
    rate AS prescriptions_per_1000
FROM read_csv('data/arpsp_iqvia_antibiotic_use.csv')
WHERE location = 'National'
  AND year = 2024
  AND age = 'All ages'
  AND sex IN ('Female', 'Male')
ORDER BY antibiotic_class, sex;
