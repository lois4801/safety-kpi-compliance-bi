import pytest

from safety_kpi_compliance_bi.schemas import ContractorCompliance, IncidentEvent, Leader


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


def test_valid_leader_passes():
    Leader("L1", "Alex Hart", "Manager", None, "Fleet").validate()
