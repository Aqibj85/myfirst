from __future__ import annotations

import argparse
import sys
from typing import List

from . import calculators as fc


def _rate_to_str(r: float) -> str:
    return f"{r*100:.4f}%"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fin-calc",
        description="Financial calculator suite",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # simple-interest
    p = sub.add_parser("simple-interest", help="Compute simple interest and total amount")
    p.add_argument("principal", type=float)
    p.add_argument("annual_rate", type=float, help="Annual rate as decimal, e.g., 0.05 for 5%")
    p.add_argument("years", type=float)

    # compound-interest
    p = sub.add_parser("compound-interest", help="Future value with periodic compounding")
    p.add_argument("principal", type=float)
    p.add_argument("annual_rate", type=float)
    p.add_argument("years", type=float)
    p.add_argument("-n", "--periods-per-year", type=int, default=1)

    # loan-payment
    p = sub.add_parser("loan-payment", help="Periodic payment for an amortizing loan")
    p.add_argument("principal", type=float)
    p.add_argument("annual_rate", type=float)
    p.add_argument("years", type=float)
    p.add_argument("-p", "--payments-per-year", type=int, default=12)

    # amortization
    p = sub.add_parser("amortization", help="Generate an amortization schedule")
    p.add_argument("principal", type=float)
    p.add_argument("annual_rate", type=float)
    p.add_argument("years", type=float)
    p.add_argument("-p", "--payments-per-year", type=int, default=12)
    p.add_argument("-x", "--extra-payment", type=float, default=0.0)

    # npv
    p = sub.add_parser("npv", help="Net present value of cashflows")
    p.add_argument("rate", type=float)
    p.add_argument("cashflows", nargs=argparse.ONE_OR_MORE, type=float, help="Space-separated cashflows (CF0 CF1 CF2 ...)")

    # irr
    p = sub.add_parser("irr", help="Internal rate of return for cashflows")
    p.add_argument("cashflows", nargs=argparse.ONE_OR_MORE, type=float)
    p.add_argument("--guess", type=float, default=0.1)

    # bond-price
    p = sub.add_parser("bond-price", help="Price of a coupon bond")
    p.add_argument("face_value", type=float)
    p.add_argument("coupon_rate", type=float)
    p.add_argument("yield_rate", type=float)
    p.add_argument("maturity_years", type=float)
    p.add_argument("-p", "--payments-per-year", type=int, default=2)

    # ytm
    p = sub.add_parser("ytm", help="Yield to maturity (APR) given bond price")
    p.add_argument("price", type=float)
    p.add_argument("face_value", type=float)
    p.add_argument("coupon_rate", type=float)
    p.add_argument("maturity_years", type=float)
    p.add_argument("-p", "--payments-per-year", type=int, default=2)

    # apy
    p = sub.add_parser("apy", help="Convert APR to APY")
    p.add_argument("apr", type=float)
    p.add_argument("-n", "--compounding", type=int, default=12)

    # apr
    p = sub.add_parser("apr", help="Convert APY to APR")
    p.add_argument("apy", type=float)
    p.add_argument("-n", "--compounding", type=int, default=12)

    # cagr
    p = sub.add_parser("cagr", help="Compound annual growth rate")
    p.add_argument("begin", type=float)
    p.add_argument("end", type=float)
    p.add_argument("years", type=float)

    # roi
    p = sub.add_parser("roi", help="Return on investment")
    p.add_argument("gain", type=float)
    p.add_argument("cost", type=float)

    # break-even-units
    p = sub.add_parser("break-even-units", help="Break-even point in units")
    p.add_argument("fixed_costs", type=float)
    p.add_argument("price_per_unit", type=float)
    p.add_argument("variable_cost_per_unit", type=float)

    return parser


def main(argv: List[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "simple-interest":
        interest, total = fc.simple_interest(args.principal, args.annual_rate, args.years)
        print(f"Interest: ${interest:,.2f}\nTotal:    ${total:,.2f}")
        return 0

    if args.command == "compound-interest":
        fv = fc.compound_interest(args.principal, args.annual_rate, args.years, args.periods_per_year)
        print(f"Future value: ${fv:,.2f}")
        return 0

    if args.command == "loan-payment":
        pmt = fc.loan_payment(args.principal, args.annual_rate, args.years, args.payments_per_year)
        print(f"Payment per period: ${pmt:,.2f}")
        return 0

    if args.command == "amortization":
        sched = fc.amortization_schedule(
            args.principal, args.annual_rate, args.years, args.payments_per_year, args.extra_payment
        )
        print("period,payment,interest,principal,balance")
        for row in sched:
            print(
                f"{row['period']},{row['payment']:.2f},{row['interest']:.2f},{row['principal']:.2f},{row['balance']:.2f}"
            )
        return 0

    if args.command == "npv":
        val = fc.npv(args.rate, args.cashflows)
        print(f"NPV: ${val:,.2f}")
        return 0

    if args.command == "irr":
        r = fc.irr(args.cashflows, guess=args.guess)
        print(f"IRR: {_rate_to_str(r)}")
        return 0

    if args.command == "bond-price":
        price = fc.bond_price(
            args.face_value, args.coupon_rate, args.yield_rate, args.maturity_years, args.payments_per_year
        )
        print(f"Price: ${price:,.2f}")
        return 0

    if args.command == "ytm":
        y = fc.yield_to_maturity(
            args.price, args.face_value, args.coupon_rate, args.maturity_years, args.payments_per_year
        )
        print(f"Yield to maturity (APR): {_rate_to_str(y)}")
        return 0

    if args.command == "apy":
        apy = fc.apy_from_apr(args.apr, args.compounding)
        print(f"APY: {_rate_to_str(apy)}")
        return 0

    if args.command == "apr":
        apr = fc.apr_from_apy(args.apy, args.compounding)
        print(f"APR: {_rate_to_str(apr)}")
        return 0

    if args.command == "cagr":
        r = fc.cagr(args.begin, args.end, args.years)
        print(f"CAGR: {_rate_to_str(r)}")
        return 0

    if args.command == "roi":
        r = fc.roi(args.gain, args.cost)
        print(f"ROI: {_rate_to_str(r)}")
        return 0

    if args.command == "break-even-units":
        units = fc.break_even_units(args.fixed_costs, args.price_per_unit, args.variable_cost_per_unit)
        print(f"Break-even units: {units:.4f}")
        return 0

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
