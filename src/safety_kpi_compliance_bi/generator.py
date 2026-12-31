"""Deterministic synthetic data generator for safety and contractor compliance analytics.

All names, identifiers, and values are invented. No employer, client, or vendor
records are used.
"""

from __future__ import annotations

import random
from datetime import date, timedelta

from .schemas import (
    ContractorCompliance,
    EventType,
    ExposureHours,
    IncidentEvent,
    InspectionRecord,
    Leader,
    RecordableClass,
    WORKGROUPS,
    WorkflowStatus,
)

SYNTHETIC_CONTRACTOR_NAMES = (
    "Northwind Field Services",
    "Cedar Ridge Contracting",
    "Harbourline Utility Works",
    "Blue Spruce Line Crews",
    "Granite Bay Civil",
    "Maple Crest Electrical",
)

FIRST_NAMES = ("Alex", "Jordan", "Sam", "Riley", "Casey", "Morgan", "Taylor", "Quinn", "Avery", "Drew")
LAST_NAMES = ("Hart", "Sloan", "Mercer", "Ellison", "Rowan", "Bennett", "Calloway", "Frost", "Keene", "Lang")


def _name(rng: random.Random) -> str:
    return f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"


def generate_leaders(seed: int = 42) -> list[Leader]:
    """Build a 4-level synthetic leadership hierarchy across three workgroups."""
    rng = random.Random(seed)
    leaders: list[Leader] = [
        Leader("L000", _name(rng), "Senior Leadership Team", None, "Power Production"),
    ]
    counter = 1
    for wg in WORKGROUPS:
        manager_id = f"L{counter:03d}"
        leaders.append(Leader(manager_id, _name(rng), "Manager", "L000", wg))
        counter += 1
        for _ in range(2):
            supervisor_id = f"L{counter:03d}"
            leaders.append(Leader(supervisor_id, _name(rng), "Supervisor", manager_id, wg))
            counter += 1
            for role in ("Senior Lead", "Lead"):
                leaders.append(Leader(f"L{counter:03d}", _name(rng), role, supervisor_id, wg))
                counter += 1
    return leaders


def generate_contractors(seed: int = 42) -> list[ContractorCompliance]:
    rng = random.Random(seed + 1)
    contractors = []
    for idx, name in enumerate(SYNTHETIC_CONTRACTOR_NAMES, start=1):
        status = rng.choice(["approved", "approved", "conditional", "deficient"])
        contractors.append(
            ContractorCompliance(
                contractor_id=f"C{idx:03d}",
                contractor_name=name,
                insurance_current=rng.random() > 0.2,
                safety_program_score=round(rng.uniform(55, 99), 1),
                training_compliance_pct=round(rng.uniform(60, 100), 1),
                open_deficiencies=rng.randint(0, 6),
                prequalification_status=status,
            )
        )
    return contractors


def _recordable(rng: random.Random, event_type: str) -> tuple[str, int, int]:
    if event_type != EventType.INJURY_ILLNESS.value:
        return RecordableClass.NOT_RECORDABLE.value, 0, 0
    roll = rng.random()
    if roll < 0.45:
        return RecordableClass.NOT_RECORDABLE.value, 0, 0
    if roll < 0.70:
        return RecordableClass.MEDICAL_TREATMENT.value, 0, 0
    if roll < 0.88:
        return RecordableClass.RESTRICTED_TRANSFER.value, 0, rng.randint(1, 12)
    if roll < 0.99:
        return RecordableClass.LOST_TIME.value, rng.randint(1, 30), rng.randint(0, 5)
    return RecordableClass.FATALITY.value, 0, 0


def generate_events(leaders: list[Leader], contractors: list[ContractorCompliance], seed: int = 42, count: int = 480) -> list[IncidentEvent]:
    rng = random.Random(seed + 2)
    assignable = [l for l in leaders if l.role in {"Supervisor", "Lead", "Senior Lead"}]
    event_types = [e.value for e in EventType]
    weights = [0.22, 0.20, 0.10, 0.08, 0.16, 0.08, 0.16]
    statuses = [s.value for s in WorkflowStatus]
    start = date(2025, 1, 1)
    events: list[IncidentEvent] = []
    for i in range(1, count + 1):
        leader = rng.choice(assignable)
        event_type = rng.choices(event_types, weights=weights, k=1)[0]
        recordable, days_away, days_restricted = _recordable(rng, event_type)
        contractor = rng.choice(contractors).contractor_id if rng.random() < 0.55 else None
        high_energy = rng.random() < 0.3
        events.append(
            IncidentEvent(
                event_id=f"E{i:05d}",
                event_date=(start + timedelta(days=rng.randint(0, 364))).isoformat(),
                event_type=event_type,
                workgroup=leader.workgroup,
                leader_id=leader.leader_id,
                contractor_id=contractor,
                recordable_class=recordable,
                days_away=days_away,
                days_restricted=days_restricted,
                high_risk=high_energy or recordable in {RecordableClass.LOST_TIME.value, RecordableClass.FATALITY.value},
                high_energy=high_energy,
                direct_control_present=rng.random() < 0.6,
                workflow_status=rng.choices(statuses, weights=[0.82, 0.08, 0.04, 0.06], k=1)[0],
                employee_id=f"EMP{rng.randint(1, 260):04d}",
            )
        )
    return events


def generate_exposure(leaders: list[Leader], seed: int = 42) -> list[ExposureHours]:
    rng = random.Random(seed + 3)
    assignable = [l for l in leaders if l.role in {"Supervisor", "Lead", "Senior Lead"}]
    rows: list[ExposureHours] = []
    for month in range(1, 13):
        for leader in assignable:
            rows.append(
                ExposureHours(
                    period=f"2025-{month:02d}",
                    workgroup=leader.workgroup,
                    leader_id=leader.leader_id,
                    hours=round(rng.uniform(1400, 3200), 1),
                )
            )
    return rows


def generate_inspections(leaders: list[Leader], seed: int = 42, per_leader_month: int = 4) -> list[InspectionRecord]:
    rng = random.Random(seed + 4)
    assignable = [l for l in leaders if l.role in {"Supervisor", "Lead", "Senior Lead"}]
    rows: list[InspectionRecord] = []
    n = 1
    for month in range(1, 13):
        for leader in assignable:
            for _ in range(per_leader_month):
                rows.append(
                    InspectionRecord(
                        inspection_id=f"I{n:05d}",
                        period=f"2025-{month:02d}",
                        workgroup=leader.workgroup,
                        leader_id=leader.leader_id,
                        planned=True,
                        completed=rng.random() < 0.86,
                    )
                )
                n += 1
    return rows


def generate_all(seed: int = 42) -> dict[str, list]:
    leaders = generate_leaders(seed)
    contractors = generate_contractors(seed)
    return {
        "leaders": leaders,
        "contractors": contractors,
        "events": generate_events(leaders, contractors, seed),
        "exposure": generate_exposure(leaders, seed),
        "inspections": generate_inspections(leaders, seed),
    }
