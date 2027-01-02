/* OSHA TRIR/LTIR Safety Incident & Compliance BI Engine — C11 Reference Implementation (safety-kpi-compliance-bi) */

double gross_margin_pct(double revenue, double cogs) {
    return revenue <= 0.0 ? 0.0 : ((revenue - cogs) / revenue) * 100.0;
}

double runway_months(double cash, double monthly_burn) {
    return monthly_burn <= 0.0 ? 999.0 : cash / monthly_burn;
}

double compute_trir(double incidents, double hours_worked) {
    return hours_worked <= 0.0 ? 0.0 : (incidents * 200000.0) / hours_worked;
}
