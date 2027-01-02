// OSHA TRIR/LTIR Safety Incident & Compliance BI Engine — Java 21 Reference Implementation (safety-kpi-compliance-bi)
public final class CoreEngine {
    public record FinancialKpi(double grossMarginPct, double ebitdaMarginPct, double runwayMonths, boolean marginAlert) {}
    public record SafetyKpi(double trir, double ltir, boolean highRisk) {}

    public static FinancialKpi computeFinancialKpis(double revenue, double cogs, double opex, double cash, double burn, double targetMargin) {
        double gm = revenue <= 0 ? 0.0 : ((revenue - cogs) / revenue) * 100.0;
        double ebitda = revenue <= 0 ? 0.0 : ((revenue - cogs - opex) / revenue) * 100.0;
        double runway = burn <= 0 ? 999.0 : cash / burn;
        return new FinancialKpi(gm, ebitda, runway, gm < targetMargin);
    }

    public static SafetyKpi computeSafetyKpis(double recordable, double lostTime, double hoursWorked, double maxTrir) {
        double trir = hoursWorked <= 0 ? 0.0 : (recordable * 200000.0) / hoursWorked;
        double ltir = hoursWorked <= 0 ? 0.0 : (lostTime * 200000.0) / hoursWorked;
        return new SafetyKpi(trir, ltir, trir > maxTrir);
    }
}
