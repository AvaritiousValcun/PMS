"""Interest arithmetic (pure)."""
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal('0.01')


def monthly_interest(opening_balance, annual_rate) -> Decimal:
    """One month's interest on the opening balance (annual rate / 12), to the cent."""
    return (Decimal(str(opening_balance)) * Decimal(str(annual_rate)) / 12) \
        .quantize(CENT, rounding=ROUND_HALF_UP)


def interest_reference(account_id: int, year: int, month: int) -> str:
    return f'INT-{account_id:06d}-{year}{month:02d}'
