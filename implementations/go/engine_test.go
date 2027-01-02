package safetykpi

import (
	"math"
	"testing"
)

func TestFinancialKPIs(t *testing.T) {
	k := ComputeFinancialKPIs(1000000, 300000, 200000, 1200000, 100000, 65)
	if math.Abs(k.GrossMarginPct-70) > 1e-9 || k.RunwayMonths != 12 || k.MarginAlert {
		t.Fatalf("unexpected financial KPI: %+v", k)
	}
}

func TestSafetyKPIs(t *testing.T) {
	s := ComputeSafetyKPIs(3, 1, 400000, 2.0)
	if math.Abs(s.TRIR-1.5) > 1e-9 || s.HighRisk {
		t.Fatalf("unexpected safety KPI: %+v", s)
	}
	high := ComputeSafetyKPIs(5, 2, 200000, 2.0)
	if !high.HighRisk {
		t.Fatal("expected high risk flag")
	}
}
