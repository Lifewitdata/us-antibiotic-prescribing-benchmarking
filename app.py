"""US Antibiotic Prescribing Benchmarking and Stewardship Analytics — Streamlit dashboard.

Reads only the small processed tables in data/processed/ (built by the notebook
from the downloaded CDC ARPSP IQVIA Antibiotic Use file). No raw CSV is loaded
here, and no IQVIA NSP/NPA/Xponent, Hadoop or Oracle data is used anywhere.

Rate = annual antibiotic prescriptions dispensed per 1,000 population
(CDC ARPSP methodology, IQVIA Xponent data).

Run:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
PROC = ROOT / "data" / "processed"


def load(name):
    return pd.read_csv(PROC / name)


st.set_page_config(
    page_title="US Antibiotic Prescribing Benchmarking", layout="wide"
)
st.title("US Antibiotic Prescribing Benchmarking and Stewardship Analytics")
st.caption(
    "CDC ARPSP IQVIA Antibiotic Use, 2019-2024. Rate = prescriptions "
    "dispensed per 1,000 population per year. This is IQVIA-sourced data "
    "via CDC, not direct IQVIA NSP / NPA / Xponent data. No sales, cost, "
    "claims or patient-level data in this file."
)

nat = load("national_class_year.csv")
trend = load("national_trend.csv")
bench = load("state_benchmark_2024.csv")
age = load("age_comparison.csv")
sex = load("sex_comparison.csv")

# --- KPI cards -----------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("National rate, 2024", "752 per 1,000", "0.0% vs 2023")
c2.metric("National rate, 2019", "765 per 1,000", "-1.7% to 2024")
c3.metric("Top state, 2024", "West Virginia: 1,216", "+61.7% vs national")
c4.metric("Lowest state, 2024", "Oregon: 464", "-38.3% vs national")

# --- Controls ------------------------------------------------------------
year = st.selectbox("Year", sorted(nat["year"].unique(), reverse=True), index=0)
cls = st.selectbox(
    "Antibiotic class (state view)",
    ["All classes", "Penicillins", "Macrolides", "Cephalosporins", "Fluoroquinolones"],
)

# --- Classes -------------------------------------------------------------
st.header("1. Which classes dominate?")
yr = nat[nat["year"] == year].copy()
yr = yr[yr["antibiotic_class"] != "All classes"].sort_values("rate", ascending=False)
st.bar_chart(yr.set_index("antibiotic_class")["rate"])
st.write(
    f"In {year}, Penicillins lead nationally. "
    "In 2024 the top three are Penicillins 171, Cephalosporins 116 and "
    "Macrolides 110 per 1,000 — 52.8% of all prescribing between them."
)

# --- Trend ---------------------------------------------------------------
st.header("2. National trend, 2019-2024")
st.line_chart(trend.set_index("year")["rate"])
st.write(
    "National rate: 765 in 2019, 613 in 2020 (-19.9%, the COVID-era dip), "
    "636 in 2021, 709 in 2022, 752 in 2023 and 752 in 2024 — flat in 2024. "
    "Net change 2019 to 2024 is -1.7%."
)

# --- States --------------------------------------------------------------
st.header("3. State benchmarking vs the national rate")
st.write(f"Class: {cls}. National rate for {cls} in 2024 is the red line.")
sb = bench[bench["antibiotic_class"] == cls].sort_values("rate", ascending=False)
nat_rate = float(
    nat[(nat["year"] == 2024) & (nat["antibiotic_class"] == cls)]["rate"].iloc[0]
)
st.bar_chart(sb.set_index("location")["rate"])
st.write(
    f"National rate for {cls} in 2024: {nat_rate:.0f} per 1,000. "
    f"Highest state: {sb.iloc[0]['location']} at {sb.iloc[0]['rate']:.0f}. "
    f"Lowest state: {sb.iloc[-1]['location']} at {sb.iloc[-1]['rate']:.0f}."
)
st.dataframe(
    sb[["rank", "location", "rate", "vs_national", "vs_national_pct"]],
    use_container_width=True,
)

# --- Age and sex ---------------------------------------------------------
st.header("4. Age and sex")
st.subheader("Age — All classes, All Sexes")
st.line_chart(
    age[age["antibiotic_class"] == "All classes"].pivot(
        index="year", columns="age", values="rate"
    )
)
st.write(
    "Children (0-19) fell hardest in 2020: 650 to 389 (-40.2%), against "
    "804 to 690 (-14.2%) at 20+. By 2024 children are back to 679 and "
    "adults are at 775."
)
st.subheader("Sex — All classes, All ages")
st.line_chart(
    sex[sex["antibiotic_class"] == "All classes"].pivot(
        index="year", columns="sex", values="rate"
    )
)
st.write(
    "Women prescribe about 1.5 times the male rate every year: "
    "905 against 596 per 1,000 in 2024, a gap of 309."
)

st.header("5. Stewardship signal")
st.write(
    "- West Virginia (1,216) and Mississippi (1,167) are IQR outliers in "
    "2024, 61.7% and 55.2% above the national rate.\n"
    "- Mississippi Macrolides (221) is double the national 110; "
    "West Virginia Cephalosporins (222) is almost double the national 116.\n"
    "- Fluoroquinolones and Lincosamides both fell 27.6% nationally from "
    "2019 to 2024, while B-lactams increased activity rose 16.1% and "
    "Tetracycline rose 19.7%.\n"
    "- This is an analytical flag for where to look first, not medical advice."
)
