// OSHA TRIR/LTIR Safety Incident & Compliance BI Engine — C# / .NET 8 Reference Implementation (safety-kpi-compliance-bi)
namespace SafetyKpiComplianceBi;

public sealed record FinancialKpi(double GrossMarginPct, double EbitdaMarginPct, double RunwayMonths, bool MarginAlert);
public sealed record SafetyKpi(double Trir, double Ltir, bool HighRisk);

public static class CoreEngine
{
    public static FinancialKpi ComputeFinancialKpis(double revenue, double cogs, double opex, double cash, double burn, double targetMargin = 90.0)
    {
        var gm = revenue <= 0 ? 0.0 : ((revenue - cogs) / revenue) * 100.0;
        var ebitda = revenue <= 0 ? 0.0 : ((revenue - cogs - opex) / revenue) * 100.0;
        var runway = burn <= 0 ? 999.0 : cash / burn;
        return new FinancialKpi(gm, ebitda, runway, gm < targetMargin);
    }

    public static SafetyKpi ComputeSafetyKpis(double recordable, double lostTime, double hoursWorked, double maxTrir = 1.5)
    {
        var trir = hoursWorked <= 0 ? 0.0 : (recordable * 200000.0) / hoursWorked;
        var ltir = hoursWorked <= 0 ? 0.0 : (lostTime * 200000.0) / hoursWorked;
        return new SafetyKpi(trir, ltir, trir > maxTrir);
    }
}
