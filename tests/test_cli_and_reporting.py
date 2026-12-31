import json
from pathlib import Path

from safety_kpi_compliance_bi.cli import main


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
