"""Human-readable identifiers (pure)."""


def membership_number(seq: int) -> str:
    return f'M-{seq:05d}'


def account_number(seq: int) -> str:
    return f'PA-{seq:06d}'


def contribution_reference(account_id: int, year: int, month: int) -> str:
    """Deterministic per account+month, so the same period always maps to the
    same reference (a second line of defence against duplicates)."""
    return f'C{account_id:03d}-{year}{month:02d}'
