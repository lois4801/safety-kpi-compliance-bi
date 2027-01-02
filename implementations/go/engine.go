// Package safetykpi provides the Go implementation of OSHA TRIR/LTIR Safety Incident & Compliance BI Engine.
package safetykpi

type FinancialKPI struct {
	GrossMarginPct  float64
	EBITDAMarginPct float64
	RunwayMonths    float64
	MarginAlert     bool
}

type SafetyKPI struct {
	TRIR     float64
	LTIR     float64
	HighRisk bool
}

func ComputeFinancialKPIs(revenue, cogs, opex, cash, monthlyBurn, targetMarginPct float64) FinancialKPI {
	gm, ebitda := 0.0, 0.0
	if revenue > 0 {
		gm = ((revenue - cogs) / revenue) * 100.0
		ebitda = ((revenue - cogs - opex) / revenue) * 100.0
	}
	runway := 999.0
	if monthlyBurn > 0 {
		runway = cash / monthlyBurn
	}
	return FinancialKPI{GrossMarginPct: gm, EBITDAMarginPct: ebitda, RunwayMonths: runway, MarginAlert: gm < targetMarginPct}
}

func ComputeSafetyKPIs(recordable, lostTime, hoursWorked, maxTRIR float64) SafetyKPI {
	trir, ltir := 0.0, 0.0
	if hoursWorked > 0 {
		trir = (recordable * 200000.0) / hoursWorked
		ltir = (lostTime * 200000.0) / hoursWorked
	}
	return SafetyKPI{TRIR: trir, LTIR: ltir, HighRisk: trir > maxTRIR}
}
