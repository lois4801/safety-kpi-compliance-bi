using Xunit;

namespace SafetyKpiComplianceBi;

public sealed class CoreEngineTests
{
    [Fact]
    public void ComputesFinancialMarginsAndRunway()
    {
        var k = CoreEngine.ComputeFinancialKpis(1_000_000, 300_000, 200_000, 1_200_000, 100_000, 65.0);
        Assert.Equal(70.0, k.GrossMarginPct, 6);
        Assert.Equal(12.0, k.RunwayMonths, 6);
        Assert.False(k.MarginAlert);
    }

    [Fact]
    public void FlagsMarginAlertBelowTarget()
    {
        var k = CoreEngine.ComputeFinancialKpis(1_000_000, 500_000, 200_000, 600_000, 150_000, 65.0);
        Assert.True(k.MarginAlert);
    }

    [Fact]
    public void ComputesSafetyTrirAndLtir()
    {
        var s = CoreEngine.ComputeSafetyKpis(3, 1, 400_000, 2.0);
        Assert.Equal(1.5, s.Trir, 6);
        Assert.False(s.HighRisk);
    }

    [Fact]
    public void FlagsHighRiskSafetySite()
    {
        Assert.True(CoreEngine.ComputeSafetyKpis(5, 2, 200_000, 2.0).HighRisk);
    }
}
