from __future__ import annotations

import math
from typing import Iterable, List, Optional, Sequence, Tuple, Dict


Money = float
Rate = float  # expressed as decimal, e.g., 5% => 0.05


def simple_interest(principal: Money, annual_rate: Rate, years: float) -> Tuple[Money, Money]:
    """
    Compute simple interest and total amount.

    Args:
        principal: Initial amount invested or loaned.
        annual_rate: Annual interest rate as a decimal (e.g., 0.05 for 5%).
        years: Time in years.

    Returns:
        A tuple of (interest_earned, total_amount).
    """
    interest = principal * annual_rate * years
    total = principal + interest
    return round(interest, 2), round(total, 2)


def compound_interest(
    principal: Money, annual_rate: Rate, years: float, periods_per_year: int = 1
) -> Money:
    """
    Compute future value with periodic compounding.

    FV = P * (1 + r/n) ** (n * t)
    """
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")
    fv = principal * (1 + annual_rate / periods_per_year) ** (periods_per_year * years)
    return round(fv, 2)


def continuous_compound(principal: Money, annual_rate: Rate, years: float) -> Money:
    """Compute future value with continuous compounding."""
    fv = principal * math.exp(annual_rate * years)
    return round(fv, 2)


def loan_payment(
    principal: Money,
    annual_rate: Rate,
    years: float,
    payments_per_year: int = 12,
) -> Money:
    """
    Compute periodic payment for an amortizing loan.

    Uses the standard PMT formula. Returns the payment amount (positive value).
    """
    if payments_per_year <= 0:
        raise ValueError("payments_per_year must be positive")
    n = int(round(years * payments_per_year))
    if n <= 0:
        raise ValueError("Total number of payments must be positive")
    r = annual_rate / payments_per_year
    if r == 0:
        payment = principal / n
    else:
        payment = principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)
    return round(payment, 2)


def amortization_schedule(
    principal: Money,
    annual_rate: Rate,
    years: float,
    payments_per_year: int = 12,
    extra_payment: Money = 0.0,
) -> List[Dict[str, Money]]:
    """
    Generate an amortization schedule.

    Returns a list of rows with keys: period, payment, interest, principal, balance.
    Payment shown is the scheduled payment plus any extra_payment.
    """
    if payments_per_year <= 0:
        raise ValueError("payments_per_year must be positive")
    n = int(round(years * payments_per_year))
    if n <= 0:
        raise ValueError("Total number of payments must be positive")
    r = annual_rate / payments_per_year
    scheduled_payment = loan_payment(principal, annual_rate, years, payments_per_year)

    balance = principal
    schedule: List[Dict[str, Money]] = []
    period = 0
    while balance > 0 and period < n + 6000:  # safety cap
        period += 1
        interest = round(balance * r, 10) if r != 0 else 0.0
        principal_component = scheduled_payment - interest
        payment = scheduled_payment
        if extra_payment > 0:
            principal_component += extra_payment
            payment += extra_payment
        if principal_component > balance:
            principal_component = balance
            payment = interest + principal_component
        balance = round(balance - principal_component, 10)
        schedule.append(
            {
                "period": period,
                "payment": round(payment, 2),
                "interest": round(interest, 2),
                "principal": round(principal_component, 2),
                "balance": round(max(balance, 0.0), 2),
            }
        )
        if period >= n and balance > 0 and extra_payment <= 0 and r > 0:
            # if no extra payment is made, we should have ended at n periods; numerical
            # rounding may leave a tiny balance; pay it off
            extra_payment = balance
    return schedule


def future_value_of_series(
    payment: Money,
    annual_rate: Rate,
    years: float,
    payments_per_year: int = 12,
    when: str = "end",
    present_value: Money = 0.0,
) -> Money:
    """
    Future value of a series of equal payments (annuity).

    Args:
        payment: periodic contribution (positive number).
        annual_rate: annual rate as decimal.
        years: total years.
        payments_per_year: compounding periods per year.
        when: 'end' for end-of-period payments (ordinary annuity), 'begin' for annuity due.
        present_value: optional initial lump sum invested at the same rate.
    """
    if payments_per_year <= 0:
        raise ValueError("payments_per_year must be positive")
    n = int(round(years * payments_per_year))
    r = annual_rate / payments_per_year
    if r == 0:
        fv_annuity = payment * n
    else:
        factor = ((1 + r) ** n - 1) / r
        if when.lower().startswith("beg"):
            factor *= (1 + r)
        fv_annuity = payment * factor
    fv_lump = present_value * (1 + r) ** n
    return round(fv_annuity + fv_lump, 2)


def payment_to_reach_future_value(
    target_future_value: Money,
    annual_rate: Rate,
    years: float,
    payments_per_year: int = 12,
    when: str = "end",
    present_value: Money = 0.0,
) -> Money:
    """
    Compute the periodic payment required to reach a target future value.
    """
    if payments_per_year <= 0:
        raise ValueError("payments_per_year must be positive")
    n = int(round(years * payments_per_year))
    if n <= 0:
        raise ValueError("Total number of payments must be positive")
    r = annual_rate / payments_per_year

    effective_target = target_future_value - present_value * (1 + r) ** n
    if r == 0:
        pmt = effective_target / n
    else:
        factor = ((1 + r) ** n - 1) / r
        if when.lower().startswith("beg"):
            factor *= (1 + r)
        pmt = effective_target / factor
    return round(pmt, 2)


def present_value(future_value: Money, annual_rate: Rate, years: float, periods_per_year: int = 1) -> Money:
    """Present value of a single future amount with periodic compounding."""
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")
    n = years * periods_per_year
    r = annual_rate / periods_per_year
    pv = future_value / ((1 + r) ** n)
    return round(pv, 2)


def npv(rate: Rate, cashflows: Sequence[Money], times: Optional[Sequence[float]] = None) -> Money:
    """
    Net Present Value of cashflows at a discount rate.

    Args:
        rate: Discount rate (decimal). For example, 10% => 0.10
        cashflows: Sequence of cash flows where index i corresponds to time i (if times not given).
                   Typically CF0 is at t=0 and may be negative (investment).
        times: Optional times for each cash flow. Must match length of cashflows.
    """
    if times is not None and len(times) != len(cashflows):
        raise ValueError("times must match cashflows length")
    total = 0.0
    if times is None:
        for t, cf in enumerate(cashflows):
            total += cf / ((1 + rate) ** t)
    else:
        for t, cf in zip(times, cashflows):
            total += cf / ((1 + rate) ** t)
    return round(total, 2)


def _npv_unrounded(rate: Rate, cashflows: Sequence[Money], times: Optional[Sequence[float]] = None) -> float:
    if times is not None and len(times) != len(cashflows):
        raise ValueError("times must match cashflows length")
    total = 0.0
    if times is None:
        for t, cf in enumerate(cashflows):
            total += cf / ((1 + rate) ** t)
    else:
        for t, cf in zip(times, cashflows):
            total += cf / ((1 + rate) ** t)
    return total


def irr(
    cashflows: Sequence[Money],
    times: Optional[Sequence[float]] = None,
    guess: Rate = 0.1,
    tol: float = 1e-7,
    max_iter: int = 100,
) -> Rate:
    """
    Internal Rate of Return for a series of cashflows.

    Uses a combination of Newton-Raphson and bisection for robustness.
    Returns the IRR as a decimal (e.g., 0.12 for 12%).
    """
    # Ensure there is at least one sign change for a valid IRR
    if not cashflows:
        raise ValueError("cashflows cannot be empty")

    # Try Newton-Raphson
    r = guess
    for _ in range(max_iter):
        # f(r) = sum(cf_t / (1+r)^t)
        if times is None:
            f = sum(cf / ((1 + r) ** t) for t, cf in enumerate(cashflows))
            df = sum(-t * cf / ((1 + r) ** (t + 1)) for t, cf in enumerate(cashflows))
        else:
            f = sum(cf / ((1 + r) ** t) for t, cf in zip(times, cashflows))
            df = sum(-t * cf / ((1 + r) ** (t + 1)) for t, cf in zip(times, cashflows))
        if abs(df) < 1e-12:
            break
        new_r = r - f / df
        if abs(new_r - r) < tol:
            return new_r
        r = new_r

    # Fallback: bracket and bisection
    # Find lower and upper bounds where function changes sign
    low = -0.9999
    high = 10.0

    def f_at(rate: float) -> float:
        return _npv_unrounded(rate, cashflows, times)

    f_low = f_at(low)
    f_high = f_at(high)

    # Expand high bound if needed
    expand_steps = 0
    while f_low * f_high > 0 and expand_steps < 50:
        high *= 2
        f_high = f_at(high)
        expand_steps += 1

    if f_low * f_high > 0:
        raise ValueError("IRR could not be bracketed; cashflows may not yield a valid IRR")

    for _ in range(200):
        mid = (low + high) / 2
        f_mid = f_at(mid)
        if abs(f_mid) < tol:
            return mid
        if f_low * f_mid < 0:
            high = mid
            f_high = f_mid
        else:
            low = mid
            f_low = f_mid
    return (low + high) / 2


def roi(gain: Money, cost: Money) -> Rate:
    """Return on investment (ROI) as a decimal."""
    if cost == 0:
        raise ValueError("cost cannot be zero")
    return (gain - cost) / cost


def cagr(begin_value: Money, end_value: Money, years: float) -> Rate:
    """Compound Annual Growth Rate as a decimal."""
    if begin_value <= 0:
        raise ValueError("begin_value must be > 0")
    if years <= 0:
        raise ValueError("years must be > 0")
    return (end_value / begin_value) ** (1 / years) - 1


def apy_from_apr(apr: Rate, compounding_periods: int = 12) -> Rate:
    """Convert APR to APY given compounding periods per year."""
    if compounding_periods <= 0:
        raise ValueError("compounding_periods must be positive")
    return (1 + apr / compounding_periods) ** compounding_periods - 1


def apr_from_apy(apy: Rate, compounding_periods: int = 12) -> Rate:
    """Convert APY to APR given compounding periods per year."""
    if compounding_periods <= 0:
        raise ValueError("compounding_periods must be positive")
    return compounding_periods * ((1 + apy) ** (1 / compounding_periods) - 1)


def bond_price(
    face_value: Money,
    coupon_rate: Rate,
    yield_rate: Rate,
    maturity_years: float,
    payments_per_year: int = 2,
) -> Money:
    """
    Price of a plain-vanilla coupon bond.
    """
    if payments_per_year <= 0:
        raise ValueError("payments_per_year must be positive")
    n = int(round(maturity_years * payments_per_year))
    coupon = face_value * coupon_rate / payments_per_year
    y = yield_rate / payments_per_year
    price = 0.0
    for t in range(1, n + 1):
        price += coupon / ((1 + y) ** t)
    price += face_value / ((1 + y) ** n)
    return round(price, 2)


def yield_to_maturity(
    price: Money,
    face_value: Money,
    coupon_rate: Rate,
    maturity_years: float,
    payments_per_year: int = 2,
    guess: Optional[Rate] = None,
) -> Rate:
    """
    Compute the yield to maturity (annualized) for a coupon bond given its price.
    Returns the nominal annual yield as a decimal.
    """
    if payments_per_year <= 0:
        raise ValueError("payments_per_year must be positive")
    n = int(round(maturity_years * payments_per_year))
    coupon = face_value * coupon_rate / payments_per_year

    def f(y: float) -> float:
        total = 0.0
        for t in range(1, n + 1):
            total += coupon / ((1 + y) ** t)
        total += face_value / ((1 + y) ** n)
        return total - price

    # Work in per-period yield then annualize
    if guess is None:
        guess = coupon_rate / payments_per_year

    y = guess
    for _ in range(100):
        # derivative
        df = 0.0
        total = 0.0
        for t in range(1, n + 1):
            total += coupon / ((1 + y) ** t)
            df += -t * coupon / ((1 + y) ** (t + 1))
        total += face_value / ((1 + y) ** n)
        df += -n * face_value / ((1 + y) ** (n + 1))
        val = total - price
        if abs(df) < 1e-12:
            break
        new_y = y - val / df
        if abs(new_y - y) < 1e-12:
            y = new_y
            break
        y = new_y

    # Fall back to bisection if Newton fails to converge
    if abs(f(y)) > 1e-8:
        low, high = -0.9999, 10.0
        f_low, f_high = f(low), f(high)
        steps = 0
        while f_low * f_high > 0 and steps < 50:
            high *= 2
            f_high = f(high)
            steps += 1
        for _ in range(200):
            mid = (low + high) / 2
            f_mid = f(mid)
            if abs(f_mid) < 1e-10:
                y = mid
                break
            if f_low * f_mid < 0:
                high, f_high = mid, f_mid
            else:
                low, f_low = mid, f_mid
        else:
            y = (low + high) / 2

    annual_yield = (1 + y) ** payments_per_year - 1
    return annual_yield


def payback_period(cashflows: Sequence[Money]) -> float:
    """
    Simple payback period in periods between the first and last cashflows.

    cashflows[0] is assumed at t=0 and typically negative. Returns fractional period.
    """
    cumulative = 0.0
    for i, cf in enumerate(cashflows):
        cumulative += cf
        if cumulative >= 0:
            if i == 0:
                return 0.0
            prev_cum = cumulative - cf
            remaining = -prev_cum
            return i - 1 + remaining / cf if cf != 0 else float(i)
    return float("inf")


def discounted_payback_period(cashflows: Sequence[Money], rate: Rate) -> float:
    """Discounted payback period given a discount rate (per period)."""
    cumulative = 0.0
    for i, cf in enumerate(cashflows):
        cumulative += cf / ((1 + rate) ** i)
        if cumulative >= 0:
            if i == 0:
                return 0.0
            prev_cum = cumulative - cf / ((1 + rate) ** i)
            remaining = -prev_cum
            return i - 1 + remaining / (cf / ((1 + rate) ** i)) if cf != 0 else float(i)
    return float("inf")


def break_even_units(
    fixed_costs: Money, price_per_unit: Money, variable_cost_per_unit: Money
) -> float:
    """
    Break-even point in units.
    """
    cm = price_per_unit - variable_cost_per_unit
    if cm <= 0:
        raise ValueError("Contribution margin must be positive")
    return fixed_costs / cm


def break_even_sales(fixed_costs: Money, contribution_margin_ratio: float) -> Money:
    """Break-even sales given contribution margin ratio (as decimal)."""
    if contribution_margin_ratio <= 0:
        raise ValueError("Contribution margin ratio must be positive")
    return fixed_costs / contribution_margin_ratio


def depreciation_straight_line(cost: Money, salvage: Money, life_years: int) -> List[Dict[str, Money]]:
    """Straight-line depreciation schedule per year."""
    if life_years <= 0:
        raise ValueError("life_years must be positive")
    base = cost - salvage
    annual = base / life_years
    schedule = []
    acc_dep = 0.0
    for year in range(1, life_years + 1):
        acc_dep += annual
        bv = cost - acc_dep
        schedule.append({"year": year, "depreciation": round(annual, 2), "accumulated": round(acc_dep, 2), "book_value": round(bv, 2)})
    return schedule


def depreciation_double_declining(cost: Money, salvage: Money, life_years: int) -> List[Dict[str, Money]]:
    """Double-declining balance depreciation schedule per year."""
    if life_years <= 0:
        raise ValueError("life_years must be positive")
    rate = 2 / life_years
    schedule = []
    acc_dep = 0.0
    book_value = cost
    for year in range(1, life_years + 1):
        dep = book_value * rate
        if book_value - dep < salvage:
            dep = book_value - salvage
        acc_dep += dep
        book_value -= dep
        schedule.append({"year": year, "depreciation": round(dep, 2), "accumulated": round(acc_dep, 2), "book_value": round(book_value, 2)})
    return schedule


def depreciation_sum_of_years_digits(cost: Money, salvage: Money, life_years: int) -> List[Dict[str, Money]]:
    """Sum-of-the-years'-digits depreciation schedule per year."""
    if life_years <= 0:
        raise ValueError("life_years must be positive")
    base = cost - salvage
    denom = life_years * (life_years + 1) / 2
    schedule = []
    acc_dep = 0.0
    for year in range(1, life_years + 1):
        remaining_life = life_years - year + 1
        dep = base * remaining_life / denom
        acc_dep += dep
        bv = cost - acc_dep
        schedule.append({"year": year, "depreciation": round(dep, 2), "accumulated": round(acc_dep, 2), "book_value": round(bv, 2)})
    return schedule
