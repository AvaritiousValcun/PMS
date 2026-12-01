from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Tuple

from ...constants import CURRENCY  # noqa: F401  (re-exported for the renderers)


@dataclass
class Column:
    key: str
    label: str
    kind: str = 'text'          # text | money | int | date


@dataclass
class ReportData:
    title: str
    columns: List[Column]
    rows: List[Dict[str, Any]]
    subtitle: str = ''                                   # human-readable filters
    summary: List[Tuple[str, str]] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    generated_by: str = ''
    generated_at: datetime = field(default_factory=datetime.utcnow)
