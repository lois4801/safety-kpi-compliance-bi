import json
import sqlite3
from dataclasses import replace
from pathlib import Path

import pytest

from safety_kpi_compliance_bi import __version__, classify_sclm, downline_ids, generate_all, rate, run_pipeline
from safety_kpi_compliance_bi.cli import main
from safety_kpi_compliance_bi.engine import build_hierarchy, contractor_scorecard
from safety_kpi_compliance_bi.generator import generate_leaders
from safety_kpi_compliance_bi.schemas import (
    ContractorCompliance,
    IncidentEvent,
    Leader,
    RecordableClass,
    SclmClass,
)


@pytest.fixture(scope="module")
def pipeline():
    report, conn = run_pipeline(generate_all(seed=42))
    yield report, conn
    conn.close()


def test_version():
    assert __version__ == "0.1.0"


def test_rate_uses_osha_base_and_zero_hours():
    assert rate(2, 200_000) == 2.0
    assert rate(1, 0) == 0.0


def test_leader_validation_rejects_self_parent():
    with pytest.raises(ValueError):
        Leader("L1", "Alex Hart", "Manager", "L1", "Fleet").validate()


def test_incident_validation_rejects_negative_days():
    event = IncidentEvent("E1", "2025-01-02", "injury_illness", "Fleet", "L1", None, "lost_time", -1, 0, True, True, True, "submitted", "EMP0001")
    with pytest.raises(ValueError):
        event.validate()


def test_contractor_validation_rejects_score_over_100():
    with pytest.raises(ValueError):
        ContractorCompliance("C1", "Northwind Field Services", True, 120, 90, 0, "approved").validate()


def test_generator_is_deterministic():
    a = generate_all(seed=7)
    b = generate_all(seed=7)
    assert [e.event_id for e in a["events"]] == [e.event_id for e in b["events"]]
    assert a["events"][0] == b["events"][0]
    assert len(a["events"]) == 480


def test_sclm_success_and_capacity():
    base = generate_all(seed=1)["events"][0]
    salute = replace(base, event_type="safety_salute", recordable_class=RecordableClass.NOT_RECORDABLE.value)
    proactive = replace(base, event_type="proactive", recordable_class=RecordableClass.NOT_RECORDABLE.value)
    assert classify_sclm(salute) == SclmClass.SUCCESS.value
    assert classify_sclm(proactive) == SclmClass.CAPACITY.value


def test_sclm_psif_for_high_energy_near_miss():
    base = generate_all(seed=1)["events"][0]
    event = replace(base, event_type="near_miss", recordable_class="not_recordable", high_energy=True)
    assert classify_sclm(event) == SclmClass.PSIF.value


def test_sclm_lsif_for_fatality():
    base = generate_all(seed=1)["events"][0]
    event = replace(base, event_type="injury_illness", recordable_class="fatality", high_energy=True)
    assert classify_sclm(event) == SclmClass.LSIF.value


def test_downline_includes_indirect_reports():
    leaders = [l.__dict__ | {} for l in generate_leaders()]
    leaders = [
        {"leader_id": l.leader_id, "parent_leader_id": l.parent_leader_id}
        for l in generate_leaders()
    ]
    children = build_hierarchy(leaders)
    top = downline_ids("L000", children)
    assert "L000" in top
    assert len(top) == len(leaders)
    leaf = next(l["leader_id"] for l in leaders if not children.get(l["leader_id"]))
    assert downline_ids(leaf, children) == {leaf}


def test_pipeline_three_phases_and_clean_quality(pipeline):
    report, conn = pipeline
    assert report.phases == [
        "extract_raw_landing",
        "transform_clean_validate_tag",
        "load_bi_marts_and_semantic_model",
    ]
    assert report.synthetic is True
    assert report.data_quality_issues == []
    assert report.row_counts["stg_events"] == 480
    assert conn.execute("SELECT COUNT(*) FROM mart_monthly_safety_kpis").fetchone()[0] > 0


def test_kpi_relationships(pipeline):
    report, _ = pipeline
    org = report.organization_kpis
    assert org["trir"] >= org["dart_rate"] >= org["lost_time_rate"]
    assert 0 <= org["inspection_completion_rate"] <= 100
    assert org["exposure_hours"] > 0


def test_leader_downline_rollup_matches_organization(pipeline):
    report, conn = pipeline
    top = next(r for r in report.leader_downlines if r["leader_id"] == "L000")
    assert top["recordable_cases"] == report.organization_kpis["recordable_cases"]
    bridge = conn.execute("SELECT COUNT(*) FROM LeaderDownlineBridge WHERE ancestor_id = 'L000'").fetchone()[0]
    assert bridge == top["downline_leader_count"]


def test_contractor_scorecard_bands(pipeline):
    report, _ = pipeline
    assert len(report.contractor_scorecards) == 6
    for card in report.contractor_scorecards:
        assert 0 <= card["compliance_score"] <= 100
        assert card["rating_band"] in {"Meets Standard", "Conditional", "Below Standard"}


def test_bad_rows_are_quarantined():
    data = generate_all(seed=3)
    bad_emp = replace(data["events"][0], event_id="EBAD1", employee_id="??")
    bad_date = replace(data["events"][1], event_id="EBAD2", event_date="31/31/2025")
    dup = replace(data["events"][2], event_id=data["events"][3].event_id)
    data["events"] = list(data["events"]) + [bad_emp, bad_date, dup]
    report, conn = run_pipeline(data)
    issues = {i["issue"] for i in report.data_quality_issues}
    assert "invalid_employee_id" in issues
    assert "invalid_event_date" in issues
    assert "duplicate_or_blank_event_id" in issues
    conn.close()


def test_cli_writes_reports(tmp_path, capsys):
    code = main(["--out", str(tmp_path), "--format", "json", "--seed", "42"])
    assert code == 0
    payload = json.loads((tmp_path / "safety_kpi_report.json").read_text())
    assert payload["synthetic"] is True
    assert (tmp_path / "leader_downlines.csv").exists()
    assert (tmp_path / "contractor_scorecards.csv").exists()
    printed = json.loads(capsys.readouterr().out)
    assert printed["organization_kpis"]["trir"] == payload["organization_kpis"]["trir"]


def test_semantic_dax_file_documents_measures():
    dax = Path(__file__).resolve().parents[1] / "semantic" / "powerbi_measures.dax"
    text = dax.read_text(encoding="utf-8")
    for token in ("Total Recordable Incident Rate (TRIR)", "DART Rate", "Severity Rate", "Leader Downlines", "Inspection Completion Rate"):
        assert token in text
