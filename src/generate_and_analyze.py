"""Healthcare Revenue & Patient Operations Analytics.

Generates a clearly-labelled SYNTHETIC multi-branch healthcare dataset
(no real patient or employer data), computes executive KPIs, and writes
charts + a KPI summary used by the README, Kaggle notebook and Power BI model.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(42)

N = 60_000
branches = ["Dubai", "Abu Dhabi", "Sharjah", "Al Ain"]
branch_p = [0.42, 0.30, 0.18, 0.10]
departments = ["Cardiology", "Orthopedics", "Internal Medicine",
               "Pediatrics", "Dermatology", "Radiology"]
dept_p = [0.18, 0.16, 0.24, 0.15, 0.12, 0.15]
dept_base_aed = {"Cardiology": 1450, "Orthopedics": 1200, "Internal Medicine": 650,
                 "Pediatrics": 420, "Dermatology": 550, "Radiology": 800}
visit_types = ["Outpatient", "Inpatient", "Emergency", "Telehealth"]
visit_p = [0.62, 0.14, 0.12, 0.12]
visit_mult = {"Outpatient": 1.0, "Inpatient": 6.5, "Emergency": 2.4, "Telehealth": 0.55}
payers = ["Insurance", "Cash", "Corporate"]
payer_p = [0.68, 0.22, 0.10]

dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 700, N), unit="D")
branch = rng.choice(branches, N, p=branch_p)
department = rng.choice(departments, N, p=dept_p)
visit_type = rng.choice(visit_types, N, p=visit_p)
payer = rng.choice(payers, N, p=payer_p)

# Appointment outcome: telehealth and cash patients no-show more often.
no_show_p = np.full(N, 0.07)
no_show_p += np.where(visit_type == "Telehealth", 0.08, 0)
no_show_p += np.where(payer == "Cash", 0.04, 0)
no_show_p += np.where(department == "Dermatology", 0.03, 0)
no_show_p = np.where(np.isin(visit_type, ["Inpatient", "Emergency"]), 0.005, no_show_p)
u = rng.random(N)
status = np.where(u < no_show_p, "No-show",
                  np.where(u < no_show_p + 0.04, "Cancelled", "Completed"))
completed = status == "Completed"

base = np.array([dept_base_aed[d] for d in department], dtype=float)
mult = np.array([visit_mult[v] for v in visit_type], dtype=float)
seasonality = 1 + 0.10 * np.sin(2 * np.pi * dates.dayofyear.values / 365.25)
billed = np.round(base * mult * seasonality * rng.lognormal(0, 0.35, N), 2)
billed = np.where(completed, billed, 0.0)

# Collection: insurance claims get denied/discounted more than cash.
collect_rate = np.where(payer == "Insurance", rng.normal(0.82, 0.10, N),
                np.where(payer == "Corporate", rng.normal(0.91, 0.05, N),
                         rng.normal(0.98, 0.02, N)))
collect_rate = np.clip(collect_rate, 0.30, 1.0)
collected = np.round(billed * collect_rate, 2)
claim_status = np.where(~completed, "Not billed",
                np.where(payer != "Insurance", "Paid",
                np.where(collect_rate < 0.65, "Denied",
                np.where(collect_rate < 0.90, "Partially paid", "Paid"))))

wait = np.clip(rng.normal(24, 12, N) + np.where(branch == "Dubai", 7, 0)
               + np.where(visit_type == "Emergency", 18, 0), 2, 120).round(0)
los = np.where(visit_type == "Inpatient",
               np.clip(rng.normal(4.2, 2.1, N), 1, 21).round(1), np.nan)
readmit = np.where(visit_type == "Inpatient",
                   (rng.random(N) < 0.09).astype(float), np.nan)

df = pd.DataFrame({
    "encounter_id": np.arange(1, N + 1),
    "patient_id": rng.integers(1, 22_001, N),
    "encounter_date": dates,
    "branch": branch,
    "department": department,
    "doctor_id": rng.integers(1, 181, N),
    "visit_type": visit_type,
    "payer": payer,
    "appointment_status": status,
    "billed_aed": billed,
    "collected_aed": collected,
    "claim_status": claim_status,
    "wait_minutes": np.where(completed, wait, np.nan),
    "length_of_stay_days": los,
    "readmission_30d": readmit,
})
df.to_csv(OUT / "synthetic_healthcare_encounters.csv", index=False)

done = df[df.appointment_status == "Completed"]
booked = df[df.visit_type.isin(["Outpatient", "Telehealth"])]
monthly = done.set_index("encounter_date").resample("M")[["billed_aed", "collected_aed"]].sum()
monthly["collection_rate"] = monthly.collected_aed / monthly.billed_aed

kpis = {
    "encounters": int(len(df)),
    "completed": int(len(done)),
    "unique_patients": int(df.patient_id.nunique()),
    "billed_aed": float(done.billed_aed.sum()),
    "collected_aed": float(done.collected_aed.sum()),
    "collection_rate": float(done.collected_aed.sum() / done.billed_aed.sum()),
    "revenue_leakage_aed": float(done.billed_aed.sum() - done.collected_aed.sum()),
    "no_show_rate_booked": float((booked.appointment_status == "No-show").mean()),
    "avg_wait_minutes": float(done.wait_minutes.mean()),
    "avg_los_days": float(done.length_of_stay_days.mean()),
    "readmission_rate": float(done.readmission_30d.mean()),
    "revenue_per_completed_encounter_aed": float(done.collected_aed.mean()),
    "denied_claim_rate_insurance": float(
        (done[done.payer == "Insurance"].claim_status == "Denied").mean()),
    "by_payer_collection_rate": {
        k: float(v.collected_aed.sum() / v.billed_aed.sum())
        for k, v in done.groupby("payer")},
    "by_branch_collected_aed": {
        k: float(v.collected_aed.sum()) for k, v in done.groupby("branch")},
    "by_department_collected_aed": {
        k: float(v.collected_aed.sum()) for k, v in done.groupby("department")},
    "no_show_by_visit_type": {
        k: float((v.appointment_status == "No-show").mean())
        for k, v in booked.groupby("visit_type")},
}
(OUT / "kpi_summary.json").write_text(json.dumps(kpis, indent=2))

plt.rcParams.update({"figure.figsize": (9, 4.6), "axes.spines.top": False,
                     "axes.spines.right": False})

fig, ax = plt.subplots()
ax.plot(monthly.index, monthly.collected_aed / 1e6, marker="o", linewidth=2)
ax.set_title("Collected revenue by month (AED millions, synthetic data)")
ax.set_ylabel("AED m"); fig.tight_layout()
fig.savefig(OUT / "monthly_collected_revenue.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots()
s = pd.Series(kpis["by_payer_collection_rate"]).sort_values() * 100
ax.barh(s.index, s.values); ax.set_xlim(0, 100)
ax.set_title("Collection rate by payer (%)"); ax.set_xlabel("% of billed collected")
for i, v in enumerate(s.values):
    ax.text(v + 1, i, f"{v:.1f}%", va="center")
fig.tight_layout(); fig.savefig(OUT / "collection_rate_by_payer.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots()
s = pd.Series(kpis["no_show_by_visit_type"]).sort_values() * 100
ax.barh(s.index, s.values)
ax.set_title("No-show rate by booked visit type (%)"); ax.set_xlabel("% no-show")
for i, v in enumerate(s.values):
    ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
fig.tight_layout(); fig.savefig(OUT / "no_show_by_visit_type.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots()
s = pd.Series(kpis["by_department_collected_aed"]).sort_values() / 1e6
ax.barh(s.index, s.values)
ax.set_title("Collected revenue by department (AED millions)")
ax.set_xlabel("AED m"); fig.tight_layout()
fig.savefig(OUT / "revenue_by_department.png", dpi=160); plt.close(fig)

print(json.dumps(kpis, indent=2))
