-- Executive BI & Compliance KPI Queries (safety-kpi-compliance-bi)
SELECT operating_site, gross_margin_pct, trir_rate, runway_months
FROM site_safety_kpis
ORDER BY gross_margin_pct DESC;

SELECT alert_flag, COUNT(*) AS units, ROUND(AVG(trir_rate), 2) AS avg_trir
FROM site_safety_kpis
GROUP BY alert_flag;

SELECT ROUND(AVG(gross_margin_pct), 2) AS portfolio_margin_pct, ROUND(MIN(runway_months), 1) AS min_runway_months
FROM site_safety_kpis;
