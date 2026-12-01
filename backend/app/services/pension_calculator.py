"""Pension projection engine (pure Python, Decimal arithmetic, no I/O).

ASSUMPTIONS (shown to the user with every result)
-------------------------------------------------
1. Contributions are paid at the END of each month and stay constant.
2. The annual return is a NOMINAL rate compounded monthly: i = r / 12.
3. Projected balance after n = years*12 months:
       FV = B * (1+i)^n  +  C * ((1+i)^n - 1) / i          (i > 0)
       FV = B + C * n                                      (i = 0)
   B = current verified balance, C = monthly employee + employer contribution.
4. Retirement income is a fixed monthly amount drawn down over `payout_years`
   with the remaining balance earning `annuity_rate`:
       P = FV * j / (1 - (1+j)^-m)     j = annuity_rate/12, m = payout_years*12
       P = FV / m                      (j = 0)
5. No inflation, tax, fees or salary growth. Figures are ILLUSTRATIVE
   SIMULATIONS, not guaranteed benefits.

All intermediate maths uses Decimal with 28 digits; only the final money values
are rounded (ROUND_HALF_UP) to 2 decimal places.
"""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP, getcontext, localcontext
from typing import List

getcontext().prec = 28
CENT = Decimal('0.01')

DISCLAIMER = (
    'This is a simulated projection based on the assumptions listed. '
    'It is not a guaranteed pension benefit.'
)


def _d(value, name: str) -> Decimal:
    try:
        return Decimal(str(value))
    except Exception:
        raise ValueError(f'{name} must be a number')


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass
class YearPoint:
    year: int
    balance: Decimal
    total_contributed: Decimal
    growth: Decimal


@dataclass
class ProjectionResult:
    current_balance: Decimal
    monthly_employee: Decimal
    monthly_employer: Decimal
    years_to_retirement: int
    annual_return: Decimal
    payout_years: int
    annuity_rate: Decimal
    projected_balance: Decimal
    total_future_contributions: Decimal
    employee_future_contributions: Decimal
    employer_future_contributions: Decimal
    investment_growth: Decimal
    estimated_monthly_benefit: Decimal
    schedule: List[YearPoint] = field(default_factory=list)
    explanation: List[str] = field(default_factory=list)
    disclaimer: str = DISCLAIMER


def future_value(balance: Decimal, monthly: Decimal, annual_rate: Decimal, months: int) -> Decimal:
    """Unrounded FV for `months` month-end contributions (see module docstring)."""
    i = annual_rate / Decimal(12)
    if i == 0:
        return balance + monthly * months
    growth = (Decimal(1) + i) ** months
    return balance * growth + monthly * (growth - Decimal(1)) / i


def monthly_drawdown(pot: Decimal, annual_rate: Decimal, payout_years: int) -> Decimal:
    """Level monthly payment that exhausts `pot` over payout_years."""
    m = payout_years * 12
    j = annual_rate / Decimal(12)
    if j == 0:
        return pot / m
    return pot * j / (Decimal(1) - (Decimal(1) + j) ** (-m))


def project(current_balance, monthly_employee, monthly_employer, years_to_retirement,
            annual_return=0, payout_years=20, annuity_rate=0) -> ProjectionResult:
    B = _d(current_balance, 'current_balance')
    ce = _d(monthly_employee, 'monthly_employee')
    cr = _d(monthly_employer, 'monthly_employer')
    r = _d(annual_return, 'annual_return')
    a = _d(annuity_rate, 'annuity_rate')

    if min(B, ce, cr) < 0:
        raise ValueError('balance and contributions cannot be negative')
    if not isinstance(years_to_retirement, int) or not 0 <= years_to_retirement <= 60:
        raise ValueError('years_to_retirement must be a whole number between 0 and 60')
    if not isinstance(payout_years, int) or not 1 <= payout_years <= 50:
        raise ValueError('payout_years must be a whole number between 1 and 50')
    for label, rate in (('annual_return', r), ('annuity_rate', a)):
        if not Decimal(0) <= rate <= Decimal('0.20'):
            raise ValueError(f'{label} must be between 0 and 0.20 (0% to 20%)')

    n = years_to_retirement * 12
    C = ce + cr
    fv = future_value(B, C, r, n)
    benefit = monthly_drawdown(fv, a, payout_years)

    total_ee, total_er = ce * n, cr * n
    schedule = []
    for y in range(0, years_to_retirement + 1):
        bal = future_value(B, C, r, y * 12)
        contributed = B + C * (y * 12)
        schedule.append(YearPoint(y, money(bal), money(contributed), money(bal - contributed)))

    explanation = [
        f'Starting verified balance: {money(B)}.',
        f'Monthly contribution: {money(ce)} employee + {money(cr)} employer = {money(C)}.',
        f'Period: {years_to_retirement} years = {n} monthly contributions.',
        (f'Assumed annual return {r * 100:.2f}% compounded monthly '
         f'(monthly rate {(r / 12) * 100:.4f}%).'),
        f'Projected balance at retirement: {money(fv)}.',
        (f'Of this, {money(B + C * n)} is money paid in (including the starting balance) '
         f'and {money(fv - B - C * n)} is simulated investment growth.'),
        (f'Estimated monthly income: balance drawn down over {payout_years} years '
         f'at {a * 100:.2f}% annual rate = {money(benefit)} per month.'),
        'Assumes level contributions, month-end payments, no inflation, tax, fees or salary growth.',
    ]

    return ProjectionResult(
        current_balance=money(B), monthly_employee=money(ce), monthly_employer=money(cr),
        years_to_retirement=years_to_retirement, annual_return=r,
        payout_years=payout_years, annuity_rate=a,
        projected_balance=money(fv),
        total_future_contributions=money(total_ee + total_er),
        employee_future_contributions=money(total_ee),
        employer_future_contributions=money(total_er),
        investment_growth=money(fv - B - C * n),
        estimated_monthly_benefit=money(benefit),
        schedule=schedule, explanation=explanation)
