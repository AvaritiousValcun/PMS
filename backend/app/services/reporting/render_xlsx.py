from decimal import Decimal
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from .data import ReportData, CURRENCY

HEADER_FILL = PatternFill('solid', fgColor='1F4E5F')
DANGEROUS = ('=', '+', '-', '@', '\t', '\r')


def safe_text(v):
    """Neutralise spreadsheet formula injection in user-supplied text."""
    s = '' if v is None else str(v)
    return "'" + s if s.startswith(DANGEROUS) else s


def render_xlsx(rd: ReportData) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = 'Report'
    ws['A1'] = rd.title
    ws['A1'].font = Font(bold=True, size=14)
    r = 2
    if rd.subtitle:
        ws.cell(r, 1, safe_text(rd.subtitle)); r += 1
    ws.cell(r, 1, f'Generated {rd.generated_at:%Y-%m-%d %H:%M} UTC by {safe_text(rd.generated_by)}'); r += 2
    for label, value in rd.summary:
        ws.cell(r, 1, safe_text(label)).font = Font(bold=True)
        ws.cell(r, 2, safe_text(value)); r += 1
    if rd.summary:
        r += 1

    header_row = r
    for c, col in enumerate(rd.columns, start=1):
        cell = ws.cell(r, c, col.label + (f' ({CURRENCY})' if col.kind == 'money' else ''))
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for row in rd.rows:
        r += 1
        for c, col in enumerate(rd.columns, start=1):
            v = row.get(col.key)
            cell = ws.cell(r, c)
            if col.kind == 'money' and v not in (None, ''):
                cell.value = float(Decimal(str(v)))
                cell.number_format = '#,##0.00'
            elif col.kind == 'int' and v not in (None, ''):
                cell.value = int(v)
            else:
                cell.value = safe_text(v)
    if rd.rows:
        ws.freeze_panes = ws.cell(header_row + 1, 1)
    for c, col in enumerate(rd.columns, start=1):
        longest = max([len(col.label)] + [len(str(x.get(col.key, ''))) for x in rd.rows[:200]])
        ws.column_dimensions[ws.cell(1, c).column_letter].width = min(40, max(12, longest + 2))
    r += 2
    for n in rd.notes:
        ws.cell(r, 1, safe_text(n)).font = Font(italic=True); r += 1
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
