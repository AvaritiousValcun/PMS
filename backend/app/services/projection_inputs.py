"""Helpers that prepare calculator inputs (pure)."""
from datetime import date


def age_on(dob: date, today: date) -> int:
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def years_to_retirement(dob: date, today: date, retirement_age: int) -> int:
    """Whole years until the normal retirement age; 0 if already reached."""
    return max(0, retirement_age - age_on(dob, today))
