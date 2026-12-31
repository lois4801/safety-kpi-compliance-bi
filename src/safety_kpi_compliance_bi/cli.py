"""Command-line interface for the synthetic safety KPI and compliance BI pipeline."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from .engine import run_pipeline
from .generator import generate_all


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="safety-kpi-bi",
        description="Run the synthetic safety Key Performance Indicator (KPI) and contractor compliance pipeline.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Deterministic synthetic data seed (default: 42).")
    parser.add_argument("--db", default=":memory:", help="SQLite database path (default: in-memory).")
    parser.add_argument("--out", default=None, help="Optional folder for JSON and Comma-Separated Values (CSV) reports.")
    parser.add_argument("--run-id", default="synthetic-safety-001")
    parser.add_argument("--format", choices=["json", "summary"], default="summary")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    data = generate_all(seed=args.seed)
    sql_dir = Path(__file__).resolve().parents[2] / "sql"
    report, conn = run_pipeline(data, db_path=args.db, run_id=args.run_id, sql_dir=sql_dir if sql_dir.exists() else None)
    payload = report.to_dict()

    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "safety_kpi_report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        _write_csv(out / "leader_downlines.csv", payload["leader_downlines"])
        _write_csv(out / "contractor_scorecards.csv", payload["contractor_scorecards"])
        _write_csv(out / "workgroup_kpis.csv", payload["workgroup_kpis"])

    if args.format == "json":
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        org = payload["organization_kpis"]
        print(f"Run {payload['run_id']} (synthetic={payload['synthetic']})")
        print("Phases: " + " -> ".join(payload["phases"]))
        print(f"Exposure hours: {org['exposure_hours']}")
        print(f"Total Recordable Incident Rate (TRIR): {org['trir']}")
        print(f"Days Away, Restricted, or Transferred (DART) Rate: {org['dart_rate']}")
        print(f"Lost Time Rate: {org['lost_time_rate']}")
        print(f"Severity Rate: {org['severity_rate']}")
        print(f"Near Miss Rate: {org['near_miss_rate']}")
        print(f"Hazard Identification Rate: {org['hazard_identification_rate']}")
        print(f"Inspection Completion Rate: {org['inspection_completion_rate']}%")
        print(f"Safety Classification and Learning Model (SCLM): {payload['sclm_distribution']}")
        print(f"Workflow bottlenecks: {payload['workflow_bottlenecks']}")
        print(f"Data quality issues quarantined: {len(payload['data_quality_issues'])}")
        print(f"Leader Downlines rows: {len(payload['leader_downlines'])}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
