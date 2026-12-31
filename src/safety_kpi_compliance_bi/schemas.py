"""Typed contracts for synthetic safety Key Performance Indicator (KPI) analytics."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
from enum import Enum
from typing import Any


OSHA_BASE_HOURS = 200_000
"""Occupational Safety and Health Administration (OSHA) rate base: incidents per 200,000 hours worked."""


class EventType(str, Enum):
    INJURY_ILLNESS = "injury_illness"
    NEAR_MISS = "near_miss"
    VEHICLE_INCIDENT = "vehicle_incident"
    OTHER_DAMAGE_LOSS = "other_damage_loss"
    PROACTIVE = "proactive"
    SAFETY_SALUTE = "safety_salute"
    HAZARD_IDENTIFICATION = "hazard_identification"


class RecordableClass(str, Enum):
    """Occupational Safety and Health Administration (OSHA) recordkeeping outcome."""

    NOT_RECORDABLE = "not_recordable"
    MEDICAL_TREATMENT = "medical_treatment"
    RESTRICTED_TRANSFER = "restricted_or_transferred"
    LOST_TIME = "lost_time"
    FATALITY = "fatality"


class SclmClass(str, Enum):
    """Safety Classification and Learning Model (SCLM) categories."""

    LSIF = "LSIF"  # Life-threatening Serious Injury or Fatality (actual)
    PSIF = "PSIF"  # Potential Serious Injury or Fatality
    HSIF = "HSIF"  # High-energy Serious Injury or Fatality precursor
    CAPACITY = "Capacity"
    SUCCESS = "Success"
    EXPOSURE = "Exposure"
    LOW_SEVERITY = "Low Severity"


class WorkflowStatus(str, Enum):
    SUBMITTED = "submitted"
    NOT_SUBMITTED = "not_submitted"
    CANNOT_BE_SUBMITTED = "cannot_be_submitted"
    MISSING_REPORT = "missing_report"


WORKGROUPS = ("Power Production", "Energy Delivery", "Fleet")
ROLES = ("Senior Leadership Team", "Manager", "Supervisor", "Lead", "Senior Lead", "Other")


@dataclass(frozen=True)
class Leader:
    leader_id: str
    leader_name: str
    role: str
    parent_leader_id: str | None
    workgroup: str

    def validate(self) -> None:
        if not self.leader_id or not self.leader_name:
            raise ValueError("leader_id and leader_name are required")
        if self.role not in ROLES:
            raise ValueError(f"unknown role: {self.role}")
        if self.workgroup not in WORKGROUPS:
            raise ValueError(f"unknown workgroup: {self.workgroup}")
        if self.parent_leader_id == self.leader_id:
            raise ValueError("a leader cannot report to themselves")


@dataclass(frozen=True)
class IncidentEvent:
    event_id: str
    event_date: str
    event_type: str
    workgroup: str
    leader_id: str
    contractor_id: str | None
    recordable_class: str
    days_away: int
    days_restricted: int
    high_risk: bool
    high_energy: bool
    direct_control_present: bool
    workflow_status: str
    employee_id: str

    def validate(self) -> None:
        if not self.event_id:
            raise ValueError("event_id is required")
        date.fromisoformat(self.event_date)
        if self.event_type not in {e.value for e in EventType}:
            raise ValueError(f"unknown event_type: {self.event_type}")
        if self.recordable_class not in {e.value for e in RecordableClass}:
            raise ValueError(f"unknown recordable_class: {self.recordable_class}")
        if self.workflow_status not in {e.value for e in WorkflowStatus}:
            raise ValueError(f"unknown workflow_status: {self.workflow_status}")
        if self.workgroup not in WORKGROUPS:
            raise ValueError(f"unknown workgroup: {self.workgroup}")
        if self.days_away < 0 or self.days_restricted < 0:
            raise ValueError("day counts cannot be negative")
        if not self.employee_id:
            raise ValueError("employee_id is required")


@dataclass(frozen=True)
class ExposureHours:
    period: str  # YYYY-MM
    workgroup: str
    leader_id: str
    hours: float

    def validate(self) -> None:
        if len(self.period) != 7 or self.period[4] != "-":
            raise ValueError("period must be YYYY-MM")
        if self.hours < 0:
            raise ValueError("exposure hours cannot be negative")
        if self.workgroup not in WORKGROUPS:
            raise ValueError(f"unknown workgroup: {self.workgroup}")


@dataclass(frozen=True)
class ContractorCompliance:
    contractor_id: str
    contractor_name: str
    insurance_current: bool
    safety_program_score: float  # 0-100
    training_compliance_pct: float  # 0-100
    open_deficiencies: int
    prequalification_status: str  # approved | conditional | deficient

    def validate(self) -> None:
        if not self.contractor_id:
            raise ValueError("contractor_id is required")
        for name, value in (
            ("safety_program_score", self.safety_program_score),
            ("training_compliance_pct", self.training_compliance_pct),
        ):
            if not 0 <= value <= 100:
                raise ValueError(f"{name} must be between 0 and 100")
        if self.open_deficiencies < 0:
            raise ValueError("open_deficiencies cannot be negative")
        if self.prequalification_status not in {"approved", "conditional", "deficient"}:
            raise ValueError("unknown prequalification_status")


@dataclass(frozen=True)
class InspectionRecord:
    inspection_id: str
    period: str
    workgroup: str
    leader_id: str
    planned: bool
    completed: bool


@dataclass
class SafetyKpiResult:
    scope: str
    exposure_hours: float
    recordable_cases: int
    dart_cases: int
    lost_time_cases: int
    days_away_or_restricted: int
    near_miss_count: int
    hazard_identification_count: int
    trir: float
    dart_rate: float
    lost_time_rate: float
    severity_rate: float
    near_miss_rate: float
    hazard_identification_rate: float
    inspection_completion_rate: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PipelineReport:
    run_id: str
    synthetic: bool
    phases: list[str]
    row_counts: dict[str, int]
    data_quality_issues: list[dict[str, Any]]
    organization_kpis: dict[str, Any]
    workgroup_kpis: list[dict[str, Any]]
    leader_downlines: list[dict[str, Any]]
    sclm_distribution: dict[str, int]
    contractor_scorecards: list[dict[str, Any]]
    workflow_bottlenecks: dict[str, int]
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
