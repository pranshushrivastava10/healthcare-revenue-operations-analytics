-- Healthcare Revenue & Patient Operations Analytics
-- SQL Server / T-SQL KPI queries (adapt DATE_TRUNC etc. for other dialects)
-- Table: fact_encounters (see docs/data_dictionary.md)

-- 1) Executive KPI summary
SELECT
    COUNT(*)                                                        AS encounters,
    SUM(CASE WHEN appointment_status = 'Completed' THEN 1 ELSE 0 END) AS completed_encounters,
    COUNT(DISTINCT patient_id)                                      AS unique_patients,
    SUM(billed_aed)                                                 AS billed_aed,
    SUM(collected_aed)                                              AS collected_aed,
    SUM(billed_aed - collected_aed)                                 AS revenue_leakage_aed,
    1.0 * SUM(collected_aed) / NULLIF(SUM(billed_aed), 0)           AS collection_rate,
    1.0 * SUM(collected_aed)
        / NULLIF(SUM(CASE WHEN appointment_status = 'Completed' THEN 1 ELSE 0 END), 0)
                                                                    AS revenue_per_completed_encounter_aed,
    AVG(wait_minutes)                                               AS avg_wait_minutes
FROM fact_encounters;

-- 2) Monthly revenue trend + collection rate
SELECT
    DATEFROMPARTS(YEAR(encounter_date), MONTH(encounter_date), 1) AS month_start,
    SUM(billed_aed)    AS billed_aed,
    SUM(collected_aed) AS collected_aed,
    1.0 * SUM(collected_aed) / NULLIF(SUM(billed_aed), 0) AS collection_rate
FROM fact_encounters
WHERE appointment_status = 'Completed'
GROUP BY DATEFROMPARTS(YEAR(encounter_date), MONTH(encounter_date), 1)
ORDER BY month_start;

-- 3) Revenue leakage by payer and claim status (where the money is stuck)
SELECT
    payer,
    claim_status,
    COUNT(*)                    AS encounters,
    SUM(billed_aed)             AS billed_aed,
    SUM(collected_aed)          AS collected_aed,
    SUM(billed_aed - collected_aed) AS leakage_aed,
    1.0 * SUM(collected_aed) / NULLIF(SUM(billed_aed), 0) AS collection_rate
FROM fact_encounters
WHERE appointment_status = 'Completed'
GROUP BY payer, claim_status
ORDER BY leakage_aed DESC;

-- 4) Branch x department performance
SELECT
    branch,
    department,
    COUNT(*)            AS completed_encounters,
    SUM(collected_aed)  AS collected_aed,
    1.0 * SUM(collected_aed) / NULLIF(SUM(billed_aed), 0) AS collection_rate,
    AVG(wait_minutes)   AS avg_wait_minutes
FROM fact_encounters
WHERE appointment_status = 'Completed'
GROUP BY branch, department
ORDER BY collected_aed DESC;

-- 5) No-show rate for booked visits, by visit type and department
SELECT
    visit_type,
    department,
    COUNT(*) AS booked_appointments,
    SUM(CASE WHEN appointment_status = 'No-show' THEN 1 ELSE 0 END) AS no_shows,
    1.0 * SUM(CASE WHEN appointment_status = 'No-show' THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0) AS no_show_rate
FROM fact_encounters
WHERE visit_type IN ('Outpatient', 'Telehealth')
GROUP BY visit_type, department
ORDER BY no_show_rate DESC;

-- 6) Inpatient quality: average length of stay and 30-day readmission
SELECT
    branch,
    department,
    COUNT(*)                 AS inpatient_encounters,
    AVG(length_of_stay_days) AS avg_length_of_stay_days,
    AVG(readmission_30d)     AS readmission_rate_30d
FROM fact_encounters
WHERE visit_type = 'Inpatient'
  AND appointment_status = 'Completed'
GROUP BY branch, department
ORDER BY readmission_rate_30d DESC;

-- 7) Doctor productivity (completed encounters + collected revenue)
SELECT
    doctor_id,
    branch,
    department,
    COUNT(*)           AS completed_encounters,
    SUM(collected_aed) AS collected_aed,
    AVG(wait_minutes)  AS avg_wait_minutes
FROM fact_encounters
WHERE appointment_status = 'Completed'
GROUP BY doctor_id, branch, department
ORDER BY collected_aed DESC;

-- 8) Repeat-patient rate (patients with 2+ completed encounters)
WITH patient_visits AS (
    SELECT patient_id, COUNT(*) AS completed_encounters
    FROM fact_encounters
    WHERE appointment_status = 'Completed'
    GROUP BY patient_id
)
SELECT
    COUNT(*) AS patients,
    SUM(CASE WHEN completed_encounters >= 2 THEN 1 ELSE 0 END) AS repeat_patients,
    1.0 * SUM(CASE WHEN completed_encounters >= 2 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0) AS repeat_patient_rate
FROM patient_visits;
