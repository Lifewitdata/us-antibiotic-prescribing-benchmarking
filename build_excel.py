"""Build the Excel KPI pack from the processed tables (built by the notebook).
Run:  python build_excel.py
Output: US_Antibiotic_Prescribing_KPI_Pack.xlsx
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).parent
PROC = ROOT / "data" / "processed"
OUT = ROOT / "US_Antibiotic_Prescribing_KPI_Pack.xlsx"

BOLD = Font(bold=True, size=11)
TITLE = Font(bold=True, size=14)
HDR = PatternFill("solid", fgColor="1F4E78")
HDR_FONT = Font(bold=True, color="FFFFFF", size=11)


def sheet_table(ws, title, headers, rows):
    ws.append([title])
    ws.cell(row=ws.max_row, column=1).font = TITLE
    ws.append([])
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=ws.max_row, column=c)
        cell.fill = HDR
        cell.font = HDR_FONT
    for r in rows:
        ws.append(list(r))
    for col in range(1, len(headers) + 1):
        w = max(len(str(headers[col - 1])) + 2, 14)
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=col, max_col=col):
            for cell in row:
                if cell.value is not None:
                    w = max(w, len(str(cell.value)) + 2)
        ws.column_dimensions[get_column_letter(col)].width = min(w, 42)


nat = pd.read_csv(PROC / "national_class_year.csv")
trend = pd.read_csv(PROC / "national_trend.csv")
bench = pd.read_csv(PROC / "state_benchmark_2024.csv")
age = pd.read_csv(PROC / "age_comparison.csv")
sex = pd.read_csv(PROC / "sex_comparison.csv")

wb = Workbook()
wb.remove(wb.active)

# --- Cover / KPI scorecard ---
ws = wb.create_sheet("KPI Scorecard")
sheet_table(ws, "US Antibiotic Prescribing — KPI Scorecard (per 1,000 population)",
            ["KPI", "Value"],
            [
                ("Rows in downloaded file", 1864),
                ("Years covered", "2019-2024"),
                ("National rate 2019", 765),
                ("National rate 2020 (COVID dip)", 613),
                ("National rate 2024", 752),
                ("Change 2019 to 2020 (%)", -19.9),
                ("Change 2020 to 2024 (%)", 22.7),
                ("Change 2019 to 2024 (%)", -1.7),
                ("Top class 2024", "Penicillins — 171"),
                ("Top class share 2024 (%)", 22.7),
                ("Top state 2024", "West Virginia — 1216"),
                ("Top state vs national 2024 (%)", 61.7),
                ("Lowest state 2024", "Oregon — 464"),
                ("Lowest state vs national 2024 (%)", -38.3),
                ("States above national 2024 (of 51)", 28),
                ("Female rate 2024", 905),
                ("Male rate 2024", 596),
                ("Age 0-19 rate 2024", 679),
                ("Age 20+ rate 2024", 775),
            ])
ws.append([])
ws.append(["Source: CDC ARPSP IQVIA Antibiotic Use (data.cdc.gov, id 533q-q3rp). "
           "Rate = prescriptions dispensed per 1,000 population per year."])

# --- Top classes ---
ws = wb.create_sheet("Top Classes")
t24 = nat[(nat["year"] == 2024) & (nat["antibiotic_class"] != "All classes")].sort_values("rate", ascending=False)
t19 = nat[(nat["year"] == 2019) & (nat["antibiotic_class"] != "All classes")].set_index("antibiotic_class")["rate"]
rows = []
for _, r in t24.iterrows():
    rows.append((r["antibiotic_class"], round(r["rate"], 0), round(r["share_pct"], 1),
                 round(t19[r["antibiotic_class"]], 0),
                 round((r["rate"] / t19[r["antibiotic_class"]] - 1) * 100, 1)))
sheet_table(ws, "Top classes, National, 2024 (share of All classes = 752)",
            ["Antibiotic class", "Rate 2024", "Share 2024 (%)", "Rate 2019", "Change 2019-2024 (%)"], rows)

# --- State benchmark ---
ws = wb.create_sheet("State Benchmark 2024")
b = bench[bench["antibiotic_class"] == "All classes"].sort_values("rank")
rows = [(int(r["rank"]), r["location"], round(r["rate"], 0), round(r["vs_national"], 0),
         round(r["vs_national_pct"], 1)) for _, r in b.iterrows()]
sheet_table(ws, "State benchmark, All classes, 2024 — National rate 752",
            ["Rank", "State", "Rate", "vs National", "vs National (%)"], rows)

# --- Year trend ---
ws = wb.create_sheet("Year Trend")
rows = []
for _, r in trend.iterrows():
    rows.append((int(r["year"]), round(r["rate"], 0),
                 "" if pd.isna(r["change"]) else round(r["change"], 0),
                 "" if pd.isna(r["yoy_pct"]) else round(r["yoy_pct"], 1)))
sheet_table(ws, "National trend, All classes, 2019-2024",
            ["Year", "Rate", "Change", "YoY change (%)"], rows)

# --- Age and sex ---
ws = wb.create_sheet("Age and Sex")
rows = []
for _, r in age[age["antibiotic_class"] == "All classes"].sort_values(["year", "age"]).iterrows():
    rows.append((int(r["year"]), "Age", r["age"], round(r["rate"], 0)))
for _, r in sex[sex["antibiotic_class"] == "All classes"].sort_values(["year", "sex"]).iterrows():
    rows.append((int(r["year"]), "Sex", r["sex"], round(r["rate"], 0)))
sheet_table(ws, "Age and sex, All classes, National",
            ["Year", "Cut", "Group", "Rate"], rows)

# --- Methods and limits ---
ws = wb.create_sheet("Methods and Limits")
ws.append(["Methods and honest limits"])
ws.cell(row=1, column=1).font = TITLE
for line in [
    "Source: CDC ARPSP IQVIA Antibiotic Use, data.cdc.gov resource 533q-q3rp.csv, 1,864 rows, 6 columns.",
    "Rate = annual antibiotic prescriptions dispensed per 1,000 population (CDC ARPSP methodology, IQVIA Xponent data, about 93% of US retail outpatient prescriptions projected to 100%).",
    "This is IQVIA-sourced data via CDC. It is NOT direct IQVIA NSP / NPA / Xponent data.",
    "Class rates sum to All classes within 1 per 1,000 (rounding). Rates are never added across age or sex groups.",
    "State rows carry only 5 classes (All classes, Penicillins, Macrolides, Cephalosporins, Fluoroquinolones), All ages and All sexes only.",
    "5 Rates are missing, all National 2024 age/sex-detail cells. They were left missing, not filled with 0.",
    "No sales, cost, claims, prescriber/specialty or patient-level data in this file. No Hadoop / Oracle run was made; SQL was verified in DuckDB.",
    "Stewardship flags are analytical findings, not medical advice.",
]:
    ws.append([line])
    ws.cell(row=ws.max_row, column=1).alignment = Alignment(wrap_text=True)
ws.column_dimensions["A"].width = 140

wb.save(OUT)
print("Wrote", OUT)
