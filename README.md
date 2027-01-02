<div align="center">

<img src="assets/hero-banner.svg" alt="safety-kpi-compliance-bi — Ivory Ledger & Forest Viridian" width="1000">

<br/>

[![CI](https://github.com/lois4801/safety-kpi-compliance-bi/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/safety-kpi-compliance-bi/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-F7F9F6?style=flat-square&labelColor=15803D)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-23%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Safety KPI & Compliance BI Warehouse</strong> — OSHA 200k-hour TRIR/LTIR rate computation, SCLM serious-incident classification, SQLite ELT marts, leader hierarchy rollups, and compliance exports.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Safety Kpi Pipeline

<div align="center">
  <img src="assets/safety-kpi-pipeline.gif" alt="safety-kpi-compliance-bi — Safety Kpi Pipeline" width="940">
</div>

**What this visual shows and why it matters:** Visualizes raw incident, exposure-hour, and inspection records flowing through Validation, SCLM Classification, SQLite Mart Materialization, and Leader Hierarchy KPI Rollups.

---

## 2. Why This Matters

Industrial, utility, and field-operations leaders rely on accurate TRIR/LTIR safety rates, Serious-Injury-and-Fatality (SCLM) classifications, and organizational hierarchy rollups for regulatory compliance. This standalone ELT + BI engine automates raw ingestion, validation, SQL mart materialization, and executive reporting.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `engine.py` | rate, classify_sclm, extract_to_raw, transform_and_validate, load_marts, build_hierarchy | OSHA 200k-hour incident rate math, SCLM rules, and SQLite ELT warehouse |
| `generator.py` | generate_all, generate_events, generate_exposure, generate_inspections | Deterministic synthetic field safety datasets across leaders and contractors |
| `schemas.py / cli.py` | IncidentEvent, Leader, safety-kpi-bi CLI | Validated safety schemas and end-to-end warehouse build CLI |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
safety-kpi-bi --help
```

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`23` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Ivory Ledger & Forest Viridian` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
## Multi-Language Implementations

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency ports of its core domain engine under `implementations/`:

| Language | Folder | Local Verification Command |
| :--- | :--- | :--- |
| **TypeScript** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go** | `implementations/go/` | `cd implementations/go && go test ./...` |
| **Java 21** | `implementations/java/` | `javac implementations/java/*.java && java -cp implementations/java CoreEngineTest` |
| **C11** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/test_core.c -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `sqlite3 :memory: < implementations/sql/schema.sql` |
