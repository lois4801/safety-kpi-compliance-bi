#include <assert.h>
#include <math.h>
#include <stdio.h>

double gross_margin_pct(double revenue, double cogs);
double runway_months(double cash, double monthly_burn);
double compute_trir(double incidents, double hours_worked);

int main(void) {
    assert(fabs(gross_margin_pct(1000000.0, 300000.0) - 70.0) < 1e-9);
    assert(fabs(runway_months(1200000.0, 100000.0) - 12.0) < 1e-9);
    assert(fabs(compute_trir(3.0, 400000.0) - 1.5) < 1e-9);
    assert(compute_trir(5.0, 200000.0) > 2.0);
    printf("C11 test_core passed (4/4)\n");
    return 0;
}
