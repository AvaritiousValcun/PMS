"""Monthly contribution period helpers (pure)."""
import calendar
from datetime import date


def month_bounds(year: int, month: int):
    if not (isinstance(year, int) and isinstance(month, int)) or not 1 <= month <= 12 \
            or not 2000 <= year <= 2100:
        raise ValueError('year must be 2000-2100 and month 1-12')
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def months_between(start, end):
    """Inclusive list of (year, month) from start to end, each a (y, m) tuple."""
    (sy, sm), (ey, em) = start, end
    if (sy, sm) > (ey, em):
        raise ValueError('start period is after end period')
    out, y, m = [], sy, sm
    while (y, m) <= (ey, em):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def missing_months(recorded, start, end):
    """Months in [start, end] with no contribution recorded."""
    have = set(recorded)
    return [ym for ym in months_between(start, end) if ym not in have]


def seed_window(today: date, count: int = 10, lag: int = 2):
    """(year, month) pairs for the demo history: `count` months ending `lag`
    months before today's month, so last month is left to record and the
    current month is still open. Oldest first."""
    index = today.year * 12 + (today.month - 1) - lag - (count - 1)
    return [(i // 12, i % 12 + 1) for i in range(index, index + count)]
