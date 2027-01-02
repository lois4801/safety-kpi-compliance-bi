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
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
