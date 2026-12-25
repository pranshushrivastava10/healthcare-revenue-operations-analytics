# Power BI model + DAX measures

## Star schema
- `fact_encounters` — one row per encounter (see `docs/data_dictionary.md`)
- `dim_date` — calendar table marked as date table, related on `encounter_date`
- `dim_branch`, `dim_department`, `dim_payer`, `dim_doctor` — conformed dimensions
- Hide foreign keys in report view; format AED measures as currency, rates as % (1 decimal)

## Core measures

```dax
Encounters = COUNTROWS ( fact_encounters )

Completed Encounters =
CALCULATE ( [Encounters], fact_encounters[appointment_status] = "Completed" )

Unique Patients = DISTINCTCOUNT ( fact_encounters[patient_id] )

Billed AED = SUM ( fact_encounters[billed_aed] )

Collected AED = SUM ( fact_encounters[collected_aed] )

Revenue Leakage AED = [Billed AED] - [Collected AED]

Collection Rate = DIVIDE ( [Collected AED], [Billed AED] )

Revenue per Completed Encounter = DIVIDE ( [Collected AED], [Completed Encounters] )

No-Show Rate =
DIVIDE (
    CALCULATE ( [Encounters], fact_encounters[appointment_status] = "No-show" ),
    CALCULATE (
        [Encounters],
        fact_encounters[visit_type] IN { "Outpatient", "Telehealth" }
    )
)

Avg Wait Minutes =
CALCULATE (
    AVERAGE ( fact_encounters[wait_minutes] ),
    fact_encounters[appointment_status] = "Completed"
)

Avg Length of Stay =
CALCULATE (
    AVERAGE ( fact_encounters[length_of_stay_days] ),
    fact_encounters[visit_type] = "Inpatient"
)

Readmission Rate 30D =
CALCULATE (
    AVERAGE ( fact_encounters[readmission_30d] ),
    fact_encounters[visit_type] = "Inpatient"
)

Denied Claim Rate =
DIVIDE (
    CALCULATE (
        [Completed Encounters],
        fact_encounters[payer] = "Insurance",
        fact_encounters[claim_status] = "Denied"
    ),
    CALCULATE ( [Completed Encounters], fact_encounters[payer] = "Insurance" )
)

Collected AED MoM % =
VAR CurrentMonth = [Collected AED]
VAR PreviousMonth =
    CALCULATE ( [Collected AED], DATEADD ( dim_date[date], -1, MONTH ) )
RETURN
    DIVIDE ( CurrentMonth - PreviousMonth, PreviousMonth )

Collected AED YTD =
CALCULATE ( [Collected AED], DATESYTD ( dim_date[date] ) )
```

## Report pages
1. **Executive overview** — KPI cards (Collected, Collection Rate, Leakage, No-Show Rate, Avg Wait), monthly trend, branch ranking
2. **Revenue cycle** — leakage by payer/claim status, denied-claim drill-through, department collection rate
3. **Patient operations** — no-show by visit type/department, wait-time distribution, doctor productivity
4. **Inpatient quality** — ALOS and 30-day readmission by branch/department
