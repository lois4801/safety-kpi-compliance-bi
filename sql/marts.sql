-- Phase 3 Load: Business Intelligence (BI) marts for the synthetic safety semantic model.

DROP TABLE IF EXISTS mart_monthly_safety_kpis;
CREATE TABLE mart_monthly_safety_kpis AS
WITH ev AS (
    SELECT period, workgroup,
           SUM(is_recordable) AS recordable_cases,
           SUM(is_dart) AS dart_cases,
           SUM(is_lost_time) AS lost_time_cases,
           SUM(days_away + days_restricted) AS days_lost_or_restricted,
           SUM(CASE WHEN event_type = 'near_miss' THEN 1 ELSE 0 END) AS near_miss_count,
           SUM(CASE WHEN event_type = 'hazard_identification' THEN 1 ELSE 0 END) AS hazard_count
    FROM stg_events GROUP BY period, workgroup
),
hrs AS (
    SELECT period, workgroup, SUM(hours) AS exposure_hours
    FROM stg_exposure_hours GROUP BY period, workgroup
)
SELECT h.period, h.workgroup, h.exposure_hours,
       COALESCE(ev.recordable_cases, 0) AS recordable_cases,
       COALESCE(ev.dart_cases, 0) AS dart_cases,
       COALESCE(ev.lost_time_cases, 0) AS lost_time_cases,
       COALESCE(ev.days_lost_or_restricted, 0) AS days_lost_or_restricted,
       COALESCE(ev.near_miss_count, 0) AS near_miss_count,
       COALESCE(ev.hazard_count, 0) AS hazard_count,
       ROUND(COALESCE(ev.recordable_cases, 0) * 200000.0 / h.exposure_hours, 3) AS trir,
       ROUND(COALESCE(ev.dart_cases, 0) * 200000.0 / h.exposure_hours, 3) AS dart_rate,
       ROUND(COALESCE(ev.lost_time_cases, 0) * 200000.0 / h.exposure_hours, 3) AS lost_time_rate
FROM hrs h LEFT JOIN ev ON ev.period = h.period AND ev.workgroup = h.workgroup;

DROP VIEW IF EXISTS vw_sclm_by_workgroup;
CREATE VIEW vw_sclm_by_workgroup AS
SELECT workgroup, sclm_class, COUNT(*) AS event_count
FROM stg_events GROUP BY workgroup, sclm_class;

DROP VIEW IF EXISTS vw_workflow_bottlenecks;
CREATE VIEW vw_workflow_bottlenecks AS
SELECT workgroup, workflow_status, COUNT(*) AS event_count
FROM stg_events GROUP BY workgroup, workflow_status;

-- Leader Downlines bridge: every ancestor -> descendant pair, including self.
DROP TABLE IF EXISTS LeaderDownlineBridge;
CREATE TABLE LeaderDownlineBridge (ancestor_id TEXT, descendant_id TEXT);
