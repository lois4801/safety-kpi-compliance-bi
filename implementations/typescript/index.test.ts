import test from "node:test";
import assert from "node:assert/strict";
import { computeFinancialKpis, computeSafetyKpis } from "./index.ts";

test("computes gross margin, EBITDA margin and runway months", () => {
  const kpi = computeFinancialKpis(1000000, 300000, 200000, 1200000, 100000, 65);
  assert.ok(Math.abs(kpi.grossMarginPct - 70) < 1e-9);
  assert.ok(Math.abs(kpi.ebitdaMarginPct - 50) < 1e-9);
  assert.equal(kpi.runwayMonths, 12);
  assert.equal(kpi.marginAlert, false);
});

test("triggers margin alert below target threshold", () => {
  const kpi = computeFinancialKpis(1000000, 500000, 200000, 600000, 150000, 65);
  assert.equal(kpi.marginAlert, true);
});

test("computes OSHA TRIR and LTIR incident rates accurately", () => {
  const s = computeSafetyKpis(3, 1, 400000, 2.0);
  assert.ok(Math.abs(s.trir - 1.5) < 1e-9);
  assert.ok(Math.abs(s.ltir - 0.5) < 1e-9);
  assert.equal(s.highRisk, false);
});

test("flags high-risk site when TRIR exceeds policy cap", () => {
  const s = computeSafetyKpis(5, 2, 200000, 2.0);
  assert.equal(s.highRisk, true);
});
