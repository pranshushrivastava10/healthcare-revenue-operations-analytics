# Healthcare Revenue & Patient Operations Analytics

**SQL + Python + Power BI-ready KPI model for a multi-branch healthcare provider**

By **Pranshu Shrivastava** — Senior Data Analyst (Power BI, SQL, Python, Microsoft Fabric)
Kochi, India · Open to UAE / Europe / remote roles and BI consulting engagements

📓 **Live notebook:** [Kaggle — Healthcare Revenue & Patient Operations Analytics](https://www.kaggle.com/code/pranshushrivas/healthcare-revenue-patient-operations-analytics)

> ⚠️ All data in this project is **synthetic** (generated with a fixed seed in
> `src/generate_and_analyze.py`). No real patient, employer, or client data is used.
> The structure mirrors real multi-location healthcare reporting: branches, departments,
> payers, claim outcomes, appointment behaviour, and inpatient quality.

## Business questions

1. How much revenue do we bill vs actually collect — and where does the leakage sit?
2. Which payer / claim outcomes drive denied and partially-paid revenue?
3. Where do patients not show up, and what is that costing in lost slots?
4. Which branches and departments create value, and where do waits hurt experience?
5. How do inpatient length of stay and 30-day readmissions look by branch?

## Headline findings (synthetic data, 60,000 encounters, Jan 2025 – Nov 2026)

| KPI | Value |
|---|---|
| Completed encounters | 53,380 |
| Unique patients | 20,612 |
| Billed | AED 96.06M |
| Collected | AED 82.87M |
| **Collection rate** | **86.3%** |
| **Revenue leakage** | **AED 13.18M** |
| Revenue per completed encounter | AED 1,553 |
| No-show rate (booked visits) | 9.4% |
| Avg wait | 29.3 min (Dubai highest at 33.3 min) |
| Avg length of stay | 4.23 days |
| 30-day readmission rate | 8.7% |

- **Insurance is the leakage engine:** 81.8% collection rate vs 97.9% cash and 91.0%
  corporate, with 4.6% of insurance encounters fully denied. Lifting insurance
  collection from 81.8% to 88% on the same billed base is worth **≈ AED 4.04M**.
- **Telehealth no-shows are double outpatient:** 16.3% vs 8.1%. Halving telehealth
  no-shows recovers ≈ AED 0.25M in completed-visit revenue — before counting the
  freed clinician slots.
- **Dubai + Cardiology dominate collected revenue** (AED 34.46M and AED 25.71M),
  so claim-quality and scheduling fixes there move the group number fastest.

![Monthly collected revenue](outputs/monthly_collected_revenue.svg)
![Collection rate by payer](outputs/collection_rate_by_payer.svg)
![No-show rate by visit type](outputs/no_show_by_visit_type.svg)
![Revenue by department](outputs/revenue_by_department.svg)

## Recommendations

1. **Revenue cycle:** pre-authorisation checks + denial root-cause tracking for
   insurance claims; weekly leakage review by payer × claim status (SQL query 3).
2. **Scheduling:** reminder + easy-reschedule flow targeted at telehealth and
   Dermatology bookings; overbook only where no-show probability is proven high.
3. **Operations:** Dubai wait-time reduction plan (33.3 min vs ~26.4 elsewhere) —
   start with Emergency and peak-hour outpatient flow.
4. **Quality:** readmission review by branch × department before tying incentives
   to length-of-stay reduction, so ALOS gains don't buy readmissions.

## What's in this repo

```
notebooks/   Kaggle-ready analysis notebook (self-contained, runs top to bottom)
sql/         T-SQL KPI queries: executive summary, leakage, no-shows, quality, productivity
powerbi/     Star-schema design + DAX measures + report page plan
docs/        Data dictionary and KPI definitions
src/         Synthetic data generation + analysis script (seed 42, reproducible)
outputs/     KPI summary JSON and charts (dataset regenerates via src/)
```

## Reproduce it

```bash
pip install pandas numpy matplotlib
python src/generate_and_analyze.py
```

## Skills demonstrated

Python (pandas, matplotlib) · SQL (T-SQL, CTEs, conditional aggregation) ·
Power BI (star schema, DAX, KPI design) · Revenue-cycle analytics ·
Healthcare operations KPIs · Executive storytelling with quantified recommendations
