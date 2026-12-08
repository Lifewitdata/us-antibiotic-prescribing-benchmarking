# US Antibiotic Prescribing Benchmarking and Stewardship Analytics

**CDC ARPSP IQVIA Antibiotic Use, 2019-2024**

## Business problem

A US Supplier Services team needs reports, dashboards and presentations on
Sales, Rx and Patient data. The questions are the ones in the IQVIA US
Supplier Services JD: turn complicated data into actionable insights,
strategies and tactics; know the IQVIA proprietary databases, methods and
frameworks; work with business KPIs; research competitors for benchmarking;
and find potential new products or markets through research.

This project answers those questions for outpatient antibiotics: which
classes drive prescribing, how prescribing moved 2019-2024, which states
sit above or below the national benchmark, how age and sex differ, and
where a stewardship review should look first.

## Data provenance — read this first

- **Source:** CDC Antimicrobial Resistance & Patient Safety Portal (ARPSP),
  Outpatient Antibiotic Use file.
- **Download link:** https://data.cdc.gov/resource/533q-q3rp.csv
  (metadata: https://data.cdc.gov/api/views/533q-q3rp)
- **File downloaded and verified in this project:**
  `data/arpsp_iqvia_antibiotic_use.csv`, 133,916 bytes, **1,864 rows,
  6 columns**, SHA-256
  `8aebe470ff977cc9dc194863346f6061461f7ffae0d6aa7a61ae388b0404afd9`
- **Columns:** `antibiotic_class`, `year`, `location`, `age`, `sex`, `rate`
- **Rate = annual antibiotic prescriptions dispensed per 1,000 population.**
  This is the CDC ARPSP definition: rates are calculated with US Census
  population data. The underlying dispensing data come from the **IQVIA
  Xponent** database — IQVIA captures about 93% of outpatient prescriptions
  dispensed in US retail pharmacies and projects to 100% coverage. Federal
  facilities are excluded.
- **This IS labelled IQVIA-sourced data via CDC. It is NOT direct IQVIA
  NSP / NPA / Xponent data**, and no IQVIA proprietary file was used.
- **Grain:** one row per antibiotic class, year, location, age cut and sex
  cut. National rows (334) and State rows (1,530) are two views of the
  same data. **Never add National and State rows together.**
- **Structure you must know before using the file:**
  - State rows (51 locations: 50 states + District of Columbia) carry
    only 5 classes — All classes, Penicillins, Macrolides,
    Cephalosporins, Fluoroquinolones — All ages and All sexes only,
    30 rows per state (5 classes x 6 years).
  - National age splits (0-19, 20+) exist for every class, All Sexes
    only. National sex splits (Female, Male) exist for every class,
    All ages only. The only age-by-sex cells are for All classes.
  - **Rates are never added across age groups or across sexes.** Age
    and sex are separate cuts of the same population. Class rates DO
    add up: the ten named classes sum to All classes within 1 per
    1,000 (rounding).
- **Missing data:** 5 Rates are missing, all National 2024 age/sex-detail
  cells (All classes 0-19 Female, All classes 0-19 Male, All classes 20+
  Female, All classes 20+ Male, and Other 0-19 All Sexes). They were left
  missing, not filled with 0. The Other class rate for 0-19 is 0.0 in
  2019-2023 — that is a recorded zero, not a missing value.

## Methods

1. Read the CSV in pandas, one small step at a time (see the notebook).
2. Check missing values, duplicates (0), negatives (0) and zeros, and
   reconcile the ten class rates against All classes for every year.
3. Flag state outliers with the 1.5 x IQR fence on the 2024 All classes
   state rates.
4. The same totals were recomputed in DuckDB from the SQL files in `sql/`
   and in the pytest suite in `tests/`; all three agree.

## Headline results — National, All ages, All sexes unless stated

| Metric | Value |
|---|---:|
| National rate 2019 | 765 per 1,000 |
| National rate 2020 | 613 per 1,000 |
| National rate 2021 | 636 per 1,000 |
| National rate 2022 | 709 per 1,000 |
| National rate 2023 | 752 per 1,000 |
| National rate 2024 | 752 per 1,000 |
| Change 2019 to 2020 | -19.9% (-152) |
| Change 2020 to 2024 (rebound) | +22.7% (+139) |
| Change 2019 to 2024 | -1.7% (-13) |
| Change 2023 to 2024 | 0.0% (flat) |
| Top class 2024 | Penicillins, 171 (22.7%) |
| 2nd / 3rd class 2024 | Cephalosporins 116 (15.4%), Macrolides 110 (14.6%) |
| Top 3 classes, share 2024 | 52.8% |
| Top 4 classes by rate, share 2024 | 66.2% |
| Four state-reported classes, share 2024 | 58.4% |
| Top state 2024 | West Virginia, 1,216 (+61.7% vs national) |
| 2nd state 2024 | Mississippi, 1,167 (+55.2%) |
| Lowest state 2024 | Oregon, 464 (-38.3%) |
| States above national 2024 | 28 of 51 |
| 6-year mean, highest state | West Virginia, 1,140.3 |
| 6-year mean, lowest state | Alaska, 409.3 |
| Female rate 2024 | 905 per 1,000 |
| Male rate 2024 | 596 per 1,000 |
| Female to Male ratio 2024 | 1.52 |
| Age 0-19 rate 2024 | 679 per 1,000 |
| Age 20+ rate 2024 | 775 per 1,000 |
| Age 0-19 change 2019 to 2020 | -40.2% (650 to 389) |
| Age 20+ change 2019 to 2020 | -14.2% (804 to 690) |

### Class change, 2019 to 2024 (National)

| Class | 2019 | 2020 | 2024 | 2019-2024 |
|---|---:|---:|---:|---:|
| B-lactams increased activity | 87 | 64 | 101 | +16.1% |
| Tetracycline | 76 | 69 | 91 | +19.7% |
| Urinary anti-infectives | 46 | 46 | 56 | +21.7% |
| Cephalosporins | 113 | 92 | 116 | +2.7% |
| Penicillins | 179 | 131 | 171 | -4.5% |
| Macrolides | 121 | 88 | 110 | -9.1% |
| Trimethoprim-sulfamethoxazole | 53 | 47 | 41 | -22.6% |
| Fluoroquinolones | 58 | 48 | 42 | -27.6% |
| Lincosamides | 29 | 26 | 21 | -27.6% |
| Other | 2 | 2 | 3 | +50.0% |
| **All classes** | **765** | **613** | **752** | **-1.7%** |

### State benchmark, All classes, 2024 (top 5 / bottom 5)

| Rank | State | Rate | vs National |
|---:|---|---:|---:|
| 1 | West Virginia | 1,216 | +61.7% |
| 2 | Mississippi | 1,167 | +55.2% |
| 3 | Kentucky | 1,089 | +44.8% |
| 4 | Louisiana | 1,047 | +39.2% |
| 5 | Alabama | 1,027 | +36.6% |
| 47 | Montana | 533 | -29.1% |
| 48 | California | 513 | -31.8% |
| 49 | Colorado | 501 | -33.4% |
| 50 | Alaska | 478 | -36.4% |
| 51 | Oregon | 464 | -38.3% |

The top 5 states in 2024 are the same five as in 2019. West Virginia
and Mississippi are IQR outliers in 2024 (upper fence 1,118); no state
is an outlier below. No state rose more than 7% from 2019 to 2024
(Alaska +6.9% is the largest rise); the largest fall is Iowa, -11.3%.

### Stewardship signal

- **Look first at the top 5 states**, class by class: Mississippi
  Macrolides 221 in 2024 is double the national 110; West Virginia
  Cephalosporins 222 is almost double the national 116; Mississippi
  Fluoroquinolones 79 is almost double the national 42.
- **Falling classes are the benchmark:** Fluoroquinolones and
  Lincosamides both fell 27.6% nationally from 2019 to 2024.
- **Rising classes need a check:** B-lactams increased activity rose
  16.1% and Tetracycline rose 19.7% over the same period — check whether
  that is substitution for the falling classes.
- **Paediatrics:** Penicillins at 0-19 are 286 per 1,000 in 2024,
  against 135 at 20+. That is where a paediatric review would start.
  Fluoroquinolones at 0-19 are 3 per 1,000 — almost no paediatric use.
- These are analytical flags for where to look first, **not medical
  advice**.

## Files

| File | What it is |
|---|---|
| `US_Antibiotic_Prescribing_Benchmarking.ipynb` | Main analysis, 296 cells, executed cleanly |
| `app.py` | Streamlit dashboard (reads `data/processed/` only) |
| `US_Antibiotic_Prescribing_KPI_Pack.xlsx` | Excel KPI pack: scorecard, top classes, state benchmark, year trend, age and sex |
| `data/arpsp_iqvia_antibiotic_use.csv` | Downloaded CDC file, 1,864 rows |
| `data/processed/` | Aggregated tables built by the notebook + `headlines.json` |
| `sql/01_national_class_year.sql` | Class rates and shares by year |
| `sql/02_state_benchmark.sql` | 2024 state ranking vs national |
| `sql/03_age_sex_comparison.sql` | Age and sex comparisons |
| `sql/04_class_change_2019_2024.sql` | Per-class change 2019-2020-2024 |
| `tests/test_headlines.py` | pytest, recomputes every headline from the raw file |
| `requirements.txt` | Python packages |
| `.gitignore` | Excludes `.venv/`, `__pycache__`, checkpoints |

## How to run

```bash
# 1. Install packages (a venv is recommended)
python -m venv .venv && .venv/bin/pip install -r requirements.txt

# 2. Re-run the notebook
.venv/bin/python -m jupyter nbconvert --to notebook --execute \
  US_Antibiotic_Prescribing_Benchmarking.ipynb \
  --output US_Antibiotic_Prescribing_Benchmarking.ipynb

# 3. Dashboard
.venv/bin/streamlit run app.py

# 4. SQL (DuckDB, from the project root)
duckdb -c ".read sql/01_national_class_year.sql"

# 5. Tests
.venv/bin/python -m pytest tests/ -q

# 6. Excel pack (rebuild from the processed tables)
.venv/bin/python build_excel.py
```

## Verification

- Notebook: 296 cells, executed end-to-end with **0 errors**.
- Tests: **8 passed, 0 failed** (`pytest tests/ -q`).
- SQL: all 4 files run in DuckDB and reconcile with pandas.
- Streamlit: smoke-tested, serves HTTP 200.
- Every headline number in this README is computed in the notebook and
  checked in `tests/test_headlines.py`.

## Honest limits

- **Rate unit is as published by CDC ARPSP**: annual prescriptions
  dispensed per 1,000 population. No other unit is claimed.
- **No sales, cost, claims, prescriber/specialty or patient-level data**
  in this file. There is no revenue, no drug cost and no patient journey.
- **No live Hadoop / Oracle run.** SQL was verified in DuckDB; the JD
  asks for Hadoop / Oracle scripts, and this project does not claim them.
- **No direct IQVIA NSP / NPA / Xponent data.** The data are IQVIA
  Xponent dispensing data as published by CDC ARPSP.
- **State rows carry only 5 classes.** The other six classes have no
  state-level rows in this file, so state benchmarking for them is not
  possible from this dataset.
- **Age and sex are separate cuts.** There is no full age-by-sex table
  except for All classes, and the 2024 All classes age-by-sex cells are
  missing in the source file.
- **Rates are not counts.** A state rate cannot be turned into a
  prescription count without that state's population, which is not in
  this file.
- **Stewardship flags are analytical, not clinical.** A high rate alone
  does not prove inappropriate prescribing.
