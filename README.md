# Financial Calculator Suite

A lightweight, pure-Python financial calculator with many of the most commonly used calculators.

- Simple interest and compound interest (periodic and continuous)
- Loan payment and amortization schedule (mortgage/auto/etc.)
- Future value and required payment for savings goals (annuities, lump sums)
- Present value
- NPV and IRR
- ROI and CAGR
- APR ↔ APY conversions
- Bond price and yield to maturity (YTM)
- Payback period (simple and discounted)
- Break-even analysis (units and sales)
- Depreciation schedules (straight-line, double-declining, sum-of-years'-digits)

All rates are decimals (e.g., 5% is `0.05`).

## Quick start (CLI)

You can run the calculators directly using the module runner.

```
python3 -m fin_calc --help

python3 -m fin_calc simple-interest 1000 0.05 3
python3 -m fin_calc compound-interest 1000 0.05 3 -n 12
python3 -m fin_calc loan-payment 300000 0.065 30 -p 12
python3 -m fin_calc amortization 300000 0.065 30 -p 12 > schedule.csv
python3 -m fin_calc npv 0.10 -1000 300 400 500 600
python3 -m fin_calc irr -1000 300 400 500 600
python3 -m fin_calc bond-price 1000 0.05 0.045 10 -p 2
python3 -m fin_calc ytm 1025 1000 0.05 10 -p 2
python3 -m fin_calc apy 0.199 -n 12
python3 -m fin_calc apr 0.219 -n 12
python3 -m fin_calc cagr 10000 16000 5
python3 -m fin_calc roi 1600 1000
python3 -m fin_calc break-even-units 50000 25 10
```

Available CLI subcommands:

- simple-interest
- compound-interest
- loan-payment
- amortization (prints CSV: period,payment,interest,principal,balance)
- npv
- irr
- bond-price
- ytm
- apy (APR ➜ APY)
- apr (APY ➜ APR)
- cagr
- roi
- break-even-units

## Programmatic usage

```
from fin_calc import calculators as fc

# Simple interest
interest, total = fc.simple_interest(1000, 0.05, 3)

# Compound interest (monthly)
fv = fc.compound_interest(1000, 0.05, 3, periods_per_year=12)

# Loan payment and amortization
pmt = fc.loan_payment(300000, 0.065, 30, payments_per_year=12)
schedule = fc.amortization_schedule(300000, 0.065, 30, payments_per_year=12)

# Savings goal: how much per month to reach $50k in 5 years given $2k today at 5% APR
target_pmt = fc.payment_to_reach_future_value(50000, 0.05, 5, payments_per_year=12, present_value=2000)

# NPV / IRR
v = fc.npv(0.10, [-1000, 300, 400, 500, 600])
r = fc.irr([-1000, 300, 400, 500, 600])

# Bond price / YTM
price = fc.bond_price(1000, 0.05, 0.045, 10, payments_per_year=2)
ytm = fc.yield_to_maturity(1025, 1000, 0.05, 10, payments_per_year=2)

# Depreciation schedules
sl = fc.depreciation_straight_line(25000, 2000, 5)
ddb = fc.depreciation_double_declining(25000, 2000, 5)
soyd = fc.depreciation_sum_of_years_digits(25000, 2000, 5)
```

## Notes

- This repository has no external dependencies and runs on Python 3.8+.
- Monetary results are rounded to 2 decimal places where appropriate. Some intermediate values may retain higher precision to reduce rounding drift.
- All rates are expressed as decimals (e.g., 6.5% is 0.065).
