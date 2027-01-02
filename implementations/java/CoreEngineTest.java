public final class CoreEngineTest {
    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        var f = CoreEngine.computeFinancialKpis(1_000_000, 300_000, 200_000, 1_200_000, 100_000, 65.0);
        check(Math.abs(f.grossMarginPct() - 70.0) < 1e-9 && f.runwayMonths() == 12.0 && !f.marginAlert(), "finance KPI failed");
        var f2 = CoreEngine.computeFinancialKpis(1_000_000, 500_000, 200_000, 600_000, 150_000, 65.0);
        check(f2.marginAlert(), "margin alert failed");
        var s = CoreEngine.computeSafetyKpis(3, 1, 400_000, 2.0);
        check(Math.abs(s.trir() - 1.5) < 1e-9 && !s.highRisk(), "safety KPI failed");
        check(CoreEngine.computeSafetyKpis(5, 2, 200_000, 2.0).highRisk(), "high risk flag failed");
        System.out.println("Java CoreEngineTest passed (4/4)");
    }
}
