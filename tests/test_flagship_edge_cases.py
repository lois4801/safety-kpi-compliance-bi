import pytest
from safety_kpi_compliance_bi.cli import main as cli_main
from safety_kpi_compliance_bi.engine import build_hierarchy, rate
from safety_kpi_compliance_bi.generator import generate_all


def test_rate_zero_exposure_returns_zero():
    assert rate(5, 0) == 0.0


def test_rate_osha_200k_calculation():
    assert rate(2, 200000, base=200000) == pytest.approx(2.0)
    assert rate(1, 100000, base=200000) == pytest.approx(2.0)


def test_generate_all_deterministic_for_same_seed():
    g1 = generate_all(seed=17)
    g2 = generate_all(seed=17)
    assert len(g1["events"]) == len(g2["events"])
    assert len(g1["leaders"]) == len(g2["leaders"])


def test_build_hierarchy_maps_leaders_to_reports():
    data = generate_all(seed=7)
    leaders = [l.__dict__ if hasattr(l, "__dict__") else l for l in data["leaders"]]
    h = build_hierarchy(leaders)
    assert isinstance(h, dict) and len(h) > 0


def test_cli_main_runs_in_tmp_dir(tmp_path, capsys):
    rc = cli_main(["--out", str(tmp_path)])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0
