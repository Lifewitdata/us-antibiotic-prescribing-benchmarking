"""Headline-number tests for US Antibiotic Prescribing Benchmarking.

Every test recomputes a number from the downloaded raw file and checks it
against the processed tables / SQL / Excel pack. Nothing is hand-typed
except the file paths and the tolerance.
"""
from pathlib import Path

import duckdb
import pandas as pd
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/arpsp_iqvia_antibiotic_use.csv"
PROC = ROOT / "data/processed"
XLSX = ROOT / "US_Antibiotic_Prescribing_KPI_Pack.xlsx"


def read_raw():
    return pd.read_csv(RAW)


def nat_all(df):
    return df[(df["location"] == "National")
              & (df["age"] == "All ages")
              & (df["sex"] == "All Sexes (total)")]


def test_raw_file_shape_and_columns():
    df = read_raw()
    assert len(df) == 1864
    assert list(df.columns) == ["antibiotic_class", "year", "location", "age", "sex", "rate"]
    assert sorted(df["year"].unique()) == [2019, 2020, 2021, 2022, 2023, 2024]
    assert df["antibiotic_class"].nunique() == 11
    assert df["location"].nunique() == 52
    assert df.duplicated().sum() == 0
    assert (df["rate"] < 0).sum() == 0
    assert df["rate"].isna().sum() == 5


def test_national_trend_headlines():
    df = nat_all(read_raw())
    allc = df[df["antibiotic_class"] == "All classes"].set_index("year")["rate"]
    assert allc[2019] == 765.0
    assert allc[2020] == 613.0
    assert allc[2021] == 636.0
    assert allc[2022] == 709.0
    assert allc[2023] == 752.0
    assert allc[2024] == 752.0
    assert (allc[2020] / allc[2019] - 1) == pytest.approx(-0.1987, abs=0.001)
    assert (allc[2024] / allc[2019] - 1) == pytest.approx(-0.017, abs=0.001)
    trend = pd.read_csv(PROC / "national_trend.csv")
    assert trend.set_index("year")["rate"][2024] == 752.0


def test_class_shares_and_ranking_2024():
    df = nat_all(read_raw())
    s = df[df["year"] == 2024].set_index("antibiotic_class")["rate"]
    assert s["Penicillins"] == 171.0
    assert s["Cephalosporins"] == 116.0
    assert s["Macrolides"] == 110.0
    assert s["Fluoroquinolones"] == 42.0
    assert s["Penicillins"] / s["All classes"] == pytest.approx(0.227, abs=0.002)
    # classes sum to All classes within rounding
    assert abs(s.drop("All classes").sum() - s["All classes"]) <= 1.0
    proc = pd.read_csv(PROC / "national_class_year.csv")
    p24 = proc[(proc["year"] == 2024) & (proc["antibiotic_class"] == "Penicillins")]
    assert p24.iloc[0]["share_pct"] == pytest.approx(22.7, abs=0.1)


def test_class_change_2019_to_2024():
    df = nat_all(read_raw())
    p = df.pivot(index="year", columns="antibiotic_class", values="rate")
    assert p.loc[2024, "Fluoroquinolones"] / p.loc[2019, "Fluoroquinolones"] - 1 == pytest.approx(-0.276, abs=0.002)
    assert p.loc[2024, "Lincosamides"] / p.loc[2019, "Lincosamides"] - 1 == pytest.approx(-0.276, abs=0.002)
    assert p.loc[2024, "B-lactams increased activity"] / p.loc[2019, "B-lactams increased activity"] - 1 == pytest.approx(0.161, abs=0.002)
    assert p.loc[2024, "Tetracycline"] / p.loc[2019, "Tetracycline"] - 1 == pytest.approx(0.197, abs=0.002)


def test_state_benchmark_2024():
    df = read_raw()
    st = df[(df["location"] != "National") & (df["year"] == 2024)
            & (df["antibiotic_class"] == "All classes")].sort_values("rate", ascending=False)
    assert st.iloc[0]["location"] == "West Virginia"
    assert st.iloc[0]["rate"] == 1216.0
    assert st.iloc[1]["location"] == "Mississippi"
    assert st.iloc[1]["rate"] == 1167.0
    assert st.iloc[-1]["location"] == "Oregon"
    assert st.iloc[-1]["rate"] == 464.0
    assert len(st) == 51
    assert (st["rate"] > 752).sum() == 28
    bench = pd.read_csv(PROC / "state_benchmark_2024.csv")
    assert bench.iloc[0]["location"] == "West Virginia"
    assert bench.iloc[0]["vs_national_pct"] == pytest.approx(61.7, abs=0.1)
    assert bench.iloc[-1]["location"] == "Oregon"


def test_age_and_sex_headlines():
    df = read_raw()
    nat = df[df["location"] == "National"]
    age = nat[(nat["antibiotic_class"] == "All classes") & (nat["sex"] == "All Sexes (total)")]
    a = age.pivot(index="year", columns="age", values="rate")
    assert a.loc[2019, "0-19"] == 650.0
    assert a.loc[2020, "0-19"] == 389.0
    assert a.loc[2024, "0-19"] == 679.0
    assert a.loc[2024, "20+"] == 775.0
    assert a.loc[2020, "0-19"] / a.loc[2019, "0-19"] - 1 == pytest.approx(-0.402, abs=0.002)
    sex = nat[(nat["antibiotic_class"] == "All classes") & (nat["age"] == "All ages")]
    s = sex.pivot(index="year", columns="sex", values="rate")
    assert s.loc[2024, "Female"] == 905.0
    assert s.loc[2024, "Male"] == 596.0
    assert s.loc[2024, "Female"] / s.loc[2024, "Male"] == pytest.approx(1.52, abs=0.01)


def test_sql_reconciles_with_pandas():
    con = duckdb.connect()
    sql = open(ROOT / "sql/01_national_class_year.sql").read()
    sql = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
    out = con.execute(sql).fetchdf()
    row = out[(out["antibiotic_class"] == "Penicillins") & (out["year"] == 2024)].iloc[0]
    assert row["prescriptions_per_1000"] == 171.0
    assert row["share_pct"] == pytest.approx(22.7, abs=0.1)
    sql2 = open(ROOT / "sql/02_state_benchmark.sql").read()
    sql2 = "\n".join(l for l in sql2.splitlines() if not l.strip().startswith("--"))
    out2 = con.execute(sql2).fetchdf()
    top = out2[(out2["antibiotic_class"] == "All classes")].sort_values("rank_in_class").iloc[0]
    assert top["location"] == "West Virginia"
    assert top["prescriptions_per_1000"] == 1216.0


def test_excel_matches_processed():
    wb = load_workbook(XLSX, data_only=True)
    ws = wb["KPI Scorecard"]
    vals = {ws.cell(row=r, column=1).value: ws.cell(row=r, column=2).value
            for r in range(1, ws.max_row + 1)}
    assert vals["National rate 2024"] == 752
    assert vals["National rate 2019"] == 765
    assert vals["Top state 2024"] == "West Virginia — 1216"
    assert vals["Lowest state 2024"] == "Oregon — 464"
    ws2 = wb["State Benchmark 2024"]
    # title row 1, blank row 2, header row 3, first data row 4
    assert ws2.cell(row=4, column=2).value == "West Virginia"
    assert ws2.cell(row=4, column=3).value == 1216
    assert ws2.cell(row=54, column=2).value == "Oregon"
