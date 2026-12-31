"""Three-phase Extract-Transform-Load (ETL) engine and safety analytics."""

from __future__ import annotations

import sqlite3
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
from typing import Any, Iterable

from .schemas import (
    OSHA_BASE_HOURS,
    ContractorCompliance,
    EventType,
    ExposureHours,
    IncidentEvent,
    InspectionRecord,
    Leader,
    PipelineReport,
    RecordableClass,
    SafetyKpiResult,
    SclmClass,
    WorkflowStatus,
)

RECORDABLE = {
    RecordableClass.MEDICAL_TREATMENT.value,
    RecordableClass.RESTRICTED_TRANSFER.value,
    RecordableClass.LOST_TIME.value,
    RecordableClass.FATALITY.value,
}
DART = {
    RecordableClass.RESTRICTED_TRANSFER.value,
    RecordableClass.LOST_TIME.value,
    RecordableClass.FATALITY.value,
}
LOST_TIME = {RecordableClass.LOST_TIME.value, RecordableClass.FATALITY.value}


def rate(numerator: float, exposure_hours: float, base: int = OSHA_BASE_HOURS) -> float:
    """Standard safety rate: numerator * 200,000 / exposure hours. Zero hours returns 0.0."""
    if exposure_hours <= 0:
        return 0.0
    return round(numerator * base / exposure_hours, 3)


def classify_sclm(event: IncidentEvent) -> str:
    """Assign a Safety Classification and Learning Model (SCLM) category.

    Rules are a transparent, synthetic teaching model:
    - Proactive safety salutes are Success; other proactive observations build Capacity.
    - Hazard identifications and near misses without high energy are Exposure.
    - An actual fatality, or a high-energy lost-time outcome with no direct control in place, is Life-threatening Serious Injury or Fatality (LSIF).
    - A high-energy lost-time outcome where a direct control was present is High-energy Serious Injury or Fatality (HSIF).
    - High-energy events or near misses where serious harm was possible are PSIF.
    - Everything else is Low Severity.
    """
    if event.event_type == EventType.SAFETY_SALUTE.value:
        return SclmClass.SUCCESS.value
    if event.event_type == EventType.PROACTIVE.value:
        return SclmClass.CAPACITY.value
    serious_actual = event.recordable_class in LOST_TIME
    if event.recordable_class == RecordableClass.FATALITY.value or (
        serious_actual and event.high_energy and not event.direct_control_present
    ):
        return SclmClass.LSIF.value
    if serious_actual and event.high_energy:
        return SclmClass.HSIF.value
    if event.high_energy and (
        event.event_type in {EventType.NEAR_MISS.value, EventType.INJURY_ILLNESS.value, EventType.VEHICLE_INCIDENT.value}
        or not event.direct_control_present
    ):
        return SclmClass.HSIF.value if serious_actual else SclmClass.PSIF.value
    if event.event_type in {EventType.HAZARD_IDENTIFICATION.value, EventType.NEAR_MISS.value}:
        return SclmClass.EXPOSURE.value
    if serious_actual:
        return SclmClass.PSIF.value
    return SclmClass.LOW_SEVERITY.value


# ---------------------------------------------------------------- Phase 1: Extract
def extract_to_raw(conn: sqlite3.Connection, data: dict[str, list]) -> dict[str, int]:
    """Phase 1 — Extract: land synthetic source records unchanged in raw_* tables."""
    cur = conn.cursor()
    specs = {
        "raw_leaders": data["leaders"],
        "raw_contractors": data["contractors"],
        "raw_events": data["events"],
        "raw_exposure_hours": data["exposure"],
        "raw_inspections": data["inspections"],
    }
    counts: dict[str, int] = {}
    for table, rows in specs.items():
        dicts = [asdict(r) for r in rows]
        cur.execute(f"DROP TABLE IF EXISTS {table}")
        if not dicts:
            counts[table] = 0
            continue
        cols = list(dicts[0].keys())
        cur.execute(f"CREATE TABLE {table} ({', '.join(c + ' TEXT' for c in cols)})")
        placeholders = ", ".join("?" for _ in cols)
        cur.executemany(
            f"INSERT INTO {table} VALUES ({placeholders})",
            [tuple(None if d[c] is None else str(d[c]) if not isinstance(d[c], bool) else int(d[c]) for c in cols) for d in dicts],
        )
        counts[table] = len(dicts)
    conn.commit()
    return counts


# ---------------------------------------------------------------- Phase 2: Transform
def _rows(conn: sqlite3.Connection, sql: str) -> list[dict[str, Any]]:
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql).fetchall()]


def transform_and_validate(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Phase 2 — Transform: type, clean, validate, and tag records into stg_* tables.

    Returns data-quality issues found (invalid employee IDs, bad dates, missing
    attributes, orphan leader references, duplicate event IDs).
    """
    issues: list[dict[str, Any]] = []
    leaders = _rows(conn, "SELECT * FROM raw_leaders")
    leader_ids = {l["leader_id"] for l in leaders}

    conn.executescript(
        """
        DROP TABLE IF EXISTS stg_leaders;
        CREATE TABLE stg_leaders AS
        SELECT leader_id, TRIM(leader_name) AS leader_name, role,
               NULLIF(parent_leader_id, '') AS parent_leader_id, workgroup
        FROM raw_leaders;

        DROP TABLE IF EXISTS stg_contractors;
        CREATE TABLE stg_contractors AS
        SELECT contractor_id, TRIM(contractor_name) AS contractor_name,
               CAST(insurance_current AS INTEGER) AS insurance_current,
               CAST(safety_program_score AS REAL) AS safety_program_score,
               CAST(training_compliance_pct AS REAL) AS training_compliance_pct,
               CAST(open_deficiencies AS INTEGER) AS open_deficiencies,
               prequalification_status
        FROM raw_contractors;

        DROP TABLE IF EXISTS stg_exposure_hours;
        CREATE TABLE stg_exposure_hours AS
        SELECT period, workgroup, leader_id, CAST(hours AS REAL) AS hours
        FROM raw_exposure_hours WHERE CAST(hours AS REAL) >= 0;

        DROP TABLE IF EXISTS stg_inspections;
        CREATE TABLE stg_inspections AS
        SELECT inspection_id, period, workgroup, leader_id,
               CAST(planned AS INTEGER) AS planned, CAST(completed AS INTEGER) AS completed
        FROM raw_inspections;
        """
    )

    conn.execute("DROP TABLE IF EXISTS stg_events")
    conn.execute(
        """
        CREATE TABLE stg_events (
            event_id TEXT PRIMARY KEY, event_date TEXT, period TEXT, event_type TEXT,
            workgroup TEXT, leader_id TEXT, contractor_id TEXT, recordable_class TEXT,
            days_away INTEGER, days_restricted INTEGER, high_risk INTEGER, high_energy INTEGER,
            direct_control_present INTEGER, workflow_status TEXT, employee_id TEXT,
            is_recordable INTEGER, is_dart INTEGER, is_lost_time INTEGER, sclm_class TEXT
        )
        """
    )
    seen: set[str] = set()
    for raw in _rows(conn, "SELECT * FROM raw_events"):
        eid = (raw.get("event_id") or "").strip()
        if not eid or eid in seen:
            issues.append({"record": eid or "(blank)", "issue": "duplicate_or_blank_event_id"})
            continue
        seen.add(eid)
        emp = (raw.get("employee_id") or "").strip()
        if not emp.startswith("EMP") or not emp[3:].isdigit():
            issues.append({"record": eid, "issue": "invalid_employee_id", "value": emp})
            continue
        try:
            from datetime import date

            event_date = date.fromisoformat(raw["event_date"])
        except (TypeError, ValueError):
            issues.append({"record": eid, "issue": "invalid_event_date", "value": raw.get("event_date")})
            continue
        missing = [k for k in ("event_type", "workgroup", "leader_id", "recordable_class") if not (raw.get(k) or "").strip()]
        if missing:
            issues.append({"record": eid, "issue": "missing_required_attribute", "fields": missing})
            continue
        if raw["leader_id"] not in leader_ids:
            issues.append({"record": eid, "issue": "orphan_leader_reference", "value": raw["leader_id"]})
            continue
        event = IncidentEvent(
            event_id=eid,
            event_date=event_date.isoformat(),
            event_type=raw["event_type"],
            workgroup=raw["workgroup"],
            leader_id=raw["leader_id"],
            contractor_id=raw.get("contractor_id") or None,
            recordable_class=raw["recordable_class"],
            days_away=int(float(raw["days_away"] or 0)),
            days_restricted=int(float(raw["days_restricted"] or 0)),
            high_risk=str(raw["high_risk"]) in {"1", "True", "true"},
            high_energy=str(raw["high_energy"]) in {"1", "True", "true"},
            direct_control_present=str(raw["direct_control_present"]) in {"1", "True", "true"},
            workflow_status=raw["workflow_status"],
            employee_id=emp,
        )
        try:
            event.validate()
        except ValueError as exc:
            issues.append({"record": eid, "issue": "schema_validation_failed", "detail": str(exc)})
            continue
        conn.execute(
            "INSERT INTO stg_events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                event.event_id, event.event_date, event.event_date[:7], event.event_type,
                event.workgroup, event.leader_id, event.contractor_id, event.recordable_class,
                event.days_away, event.days_restricted, int(event.high_risk), int(event.high_energy),
                int(event.direct_control_present), event.workflow_status, event.employee_id,
                int(event.recordable_class in RECORDABLE), int(event.recordable_class in DART),
                int(event.recordable_class in LOST_TIME), classify_sclm(event),
            ),
        )
    conn.commit()
    return issues


# ---------------------------------------------------------------- Phase 3: Load
MART_SQL = """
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
"""


def load_marts(conn: sqlite3.Connection, sql_dir: Path | None = None) -> None:
    """Phase 3 — Load: publish BI-ready marts and views for the semantic model."""
    sql = MART_SQL
    if sql_dir is not None and (sql_dir / "marts.sql").exists():
        sql = (sql_dir / "marts.sql").read_text(encoding="utf-8")
    conn.executescript(sql)
    _populate_downline_bridge(conn)
    conn.commit()


def _populate_downline_bridge(conn: sqlite3.Connection) -> None:
    """Materialize the Leader Downlines bridge (ancestor -> descendant, including self)."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS LeaderDownlineBridge (ancestor_id TEXT, descendant_id TEXT)"
    )
    conn.execute("DELETE FROM LeaderDownlineBridge")
    leaders = _rows(conn, "SELECT leader_id, parent_leader_id FROM stg_leaders")
    children = build_hierarchy(leaders)
    pairs = []
    for l in leaders:
        for descendant in sorted(downline_ids(l["leader_id"], children)):
            pairs.append((l["leader_id"], descendant))
    conn.executemany("INSERT INTO LeaderDownlineBridge VALUES (?, ?)", pairs)


# ---------------------------------------------------------------- Analytics
def _kpi_for_scope(
    scope: str,
    events: list[dict[str, Any]],
    exposure_hours: float,
    inspections: list[dict[str, Any]],
) -> SafetyKpiResult:
    recordable = sum(int(e["is_recordable"]) for e in events)
    dart = sum(int(e["is_dart"]) for e in events)
    lost = sum(int(e["is_lost_time"]) for e in events)
    days = sum(int(e["days_away"]) + int(e["days_restricted"]) for e in events)
    near = sum(1 for e in events if e["event_type"] == EventType.NEAR_MISS.value)
    hazards = sum(1 for e in events if e["event_type"] == EventType.HAZARD_IDENTIFICATION.value)
    planned = sum(int(i["planned"]) for i in inspections)
    completed = sum(int(i["completed"]) for i in inspections if int(i["planned"]))
    return SafetyKpiResult(
        scope=scope,
        exposure_hours=round(exposure_hours, 1),
        recordable_cases=recordable,
        dart_cases=dart,
        lost_time_cases=lost,
        days_away_or_restricted=days,
        near_miss_count=near,
        hazard_identification_count=hazards,
        trir=rate(recordable, exposure_hours),
        dart_rate=rate(dart, exposure_hours),
        lost_time_rate=rate(lost, exposure_hours),
        severity_rate=rate(days, exposure_hours),
        near_miss_rate=rate(near, exposure_hours),
        hazard_identification_rate=rate(hazards, exposure_hours),
        inspection_completion_rate=round(100.0 * completed / planned, 2) if planned else 0.0,
    )


def build_hierarchy(leaders: list[dict[str, Any]]) -> dict[str, list[str]]:
    children: dict[str, list[str]] = defaultdict(list)
    for l in leaders:
        if l["parent_leader_id"]:
            children[l["parent_leader_id"]].append(l["leader_id"])
    return children


def downline_ids(leader_id: str, children: dict[str, list[str]]) -> set[str]:
    """Leader Downlines: the leader plus every direct and indirect report."""
    result = {leader_id}
    stack = [leader_id]
    while stack:
        current = stack.pop()
        for child in children.get(current, []):
            if child not in result:
                result.add(child)
                stack.append(child)
    return result


def contractor_scorecard(c: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    """Weighted contractor compliance score (0-100) and rating band."""
    insurance = 100.0 if int(c["insurance_current"]) else 0.0
    deficiency_score = max(0.0, 100.0 - 15.0 * int(c["open_deficiencies"]))
    status_score = {"approved": 100.0, "conditional": 60.0, "deficient": 20.0}[c["prequalification_status"]]
    score = round(
        0.25 * insurance
        + 0.30 * float(c["safety_program_score"])
        + 0.20 * float(c["training_compliance_pct"])
        + 0.15 * deficiency_score
        + 0.10 * status_score,
        1,
    )
    band = "Meets Standard" if score >= 85 else ("Conditional" if score >= 70 else "Below Standard")
    own = [e for e in events if e["contractor_id"] == c["contractor_id"]]
    return {
        "contractor_id": c["contractor_id"],
        "contractor_name": c["contractor_name"],
        "compliance_score": score,
        "rating_band": band,
        "open_deficiencies": int(c["open_deficiencies"]),
        "events": len(own),
        "recordable_cases": sum(int(e["is_recordable"]) for e in own),
        "high_risk_events": sum(int(e["high_risk"]) for e in own),
    }


def compute_analytics(conn: sqlite3.Connection) -> dict[str, Any]:
    events = _rows(conn, "SELECT * FROM stg_events")
    exposure = _rows(conn, "SELECT * FROM stg_exposure_hours")
    inspections = _rows(conn, "SELECT * FROM stg_inspections")
    leaders = _rows(conn, "SELECT * FROM stg_leaders")
    contractors = _rows(conn, "SELECT * FROM stg_contractors")

    org = _kpi_for_scope("Organization", events, sum(float(x["hours"]) for x in exposure), inspections)

    workgroups = []
    for wg in sorted({x["workgroup"] for x in exposure}):
        workgroups.append(
            _kpi_for_scope(
                wg,
                [e for e in events if e["workgroup"] == wg],
                sum(float(x["hours"]) for x in exposure if x["workgroup"] == wg),
                [i for i in inspections if i["workgroup"] == wg],
            ).to_dict()
        )

    children = build_hierarchy(leaders)
    downlines = []
    for l in leaders:
        ids = downline_ids(l["leader_id"], children)
        kpi = _kpi_for_scope(
            l["leader_id"],
            [e for e in events if e["leader_id"] in ids],
            sum(float(x["hours"]) for x in exposure if x["leader_id"] in ids),
            [i for i in inspections if i["leader_id"] in ids],
        ).to_dict()
        kpi.update(
            {
                "leader_id": l["leader_id"],
                "leader_name": l["leader_name"],
                "role": l["role"],
                "workgroup": l["workgroup"],
                "downline_leader_count": len(ids),
            }
        )
        downlines.append(kpi)

    sclm: dict[str, int] = defaultdict(int)
    bottlenecks: dict[str, int] = defaultdict(int)
    for e in events:
        sclm[e["sclm_class"]] += 1
        bottlenecks[e["workflow_status"]] += 1

    scorecards = sorted(
        (contractor_scorecard(c, events) for c in contractors),
        key=lambda s: s["compliance_score"],
    )
    return {
        "organization_kpis": org.to_dict(),
        "workgroup_kpis": workgroups,
        "leader_downlines": downlines,
        "sclm_distribution": dict(sorted(sclm.items())),
        "contractor_scorecards": scorecards,
        "workflow_bottlenecks": dict(sorted(bottlenecks.items())),
    }


def run_pipeline(data: dict[str, list], db_path: str | Path = ":memory:", run_id: str = "synthetic-safety-001", sql_dir: Path | None = None) -> tuple[PipelineReport, sqlite3.Connection]:
    conn = sqlite3.connect(str(db_path))
    counts = extract_to_raw(conn, data)
    issues = transform_and_validate(conn)
    load_marts(conn, sql_dir)
    analytics = compute_analytics(conn)
    counts.update(
        {
            "stg_events": conn.execute("SELECT COUNT(*) FROM stg_events").fetchone()[0],
            "mart_monthly_safety_kpis": conn.execute("SELECT COUNT(*) FROM mart_monthly_safety_kpis").fetchone()[0],
        }
    )
    report = PipelineReport(
        run_id=run_id,
        synthetic=True,
        phases=["extract_raw_landing", "transform_clean_validate_tag", "load_bi_marts_and_semantic_model"],
        row_counts=counts,
        data_quality_issues=issues,
        notes=[
            "All records are synthetic and generated deterministically.",
            "Rates use the Occupational Safety and Health Administration (OSHA) base of 200,000 hours.",
        ],
        **analytics,
    )
    return report, conn
