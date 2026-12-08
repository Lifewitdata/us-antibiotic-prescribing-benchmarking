# SQL

Four queries, all verified in DuckDB against the downloaded CSV and
reconciled with the pandas notebook. Run them from the project root:

```bash
duckdb -c ".read sql/01_national_class_year.sql"
duckdb -c ".read sql/02_state_benchmark.sql"
duckdb -c ".read sql/03_age_sex_comparison.sql"
duckdb -c ".read sql/04_class_change_2019_2024.sql"
```

Or in Python: `duckdb.sql(open('sql/01_national_class_year.sql').read())`.

## Dialect

- **DuckDB** is what was run live here. The queries use only standard
  SQL (`read_csv`, `RANK() OVER`, `CASE WHEN`, `ROUND`) and also run in
  PostgreSQL once the CSV is loaded into a table of the same column names.
- **Hadoop / Oracle were NOT run live.** The IQVIA JD asks for scripts on
  Hadoop / Oracle; this project uses DuckDB as the local stand-in and does
  not claim a Hadoop or Oracle run.

## Files

| File | Question |
|---|---|
| `01_national_class_year.sql` | Class rates and shares by year, National |
| `02_state_benchmark.sql` | 2024 state ranking vs the National rate, by class |
| `03_age_sex_comparison.sql` | Age (0-19 vs 20+) and sex (Female vs Male), National |
| `04_class_change_2019_2024.sql` | Per-class change 2019 to 2020, 2019 to 2024, 2020 to 2024 |

## Rules the SQL follows

- National headline numbers use National rows only; state benchmarking
  uses State rows only. The two are never added together.
- Rates are never added across age groups or across sexes.
- Class rates sum to All classes within 1 per 1,000 (rounding).
