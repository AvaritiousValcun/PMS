from decimal import Decimal
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from .data import ReportData, CURRENCY

NAVY = colors.HexColor('#1F4E5F')


def _fmt(col, v):
    if v in (None, ''):
        return ''
    if col.kind == 'money':
        return f'{Decimal(str(v)):,.2f}'
    return str(v)


def render_pdf(rd: ReportData) -> bytes:
    wide = len(rd.columns) > 6
    page = landscape(A4) if wide else A4
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=page, leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm, title=rd.title)
    ss = getSampleStyleSheet()
    small = ParagraphStyle('small', parent=ss['BodyText'], fontSize=7.5, leading=9)
    small_r = ParagraphStyle('small_r', parent=small, alignment=2)
    head = ParagraphStyle('head', parent=small, textColor=colors.white, fontName='Helvetica-Bold')
    story = [Paragraph(escape(rd.title), ss['Title'])]
    if rd.subtitle:
        story.append(Paragraph(escape(rd.subtitle), ss['BodyText']))
    story.append(Paragraph(escape(f'Generated {rd.generated_at:%Y-%m-%d %H:%M} UTC by {rd.generated_by}'),
                           small))
    story.append(Spacer(1, 6 * mm))

    if rd.summary:
        t = Table([[Paragraph(f'<b>{escape(k)}</b>', ss['BodyText']), Paragraph(escape(v), ss['BodyText'])]
                   for k, v in rd.summary], colWidths=[60 * mm, None], hAlign='LEFT')
        t.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 0.25, colors.lightgrey),
                               ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
        story += [t, Spacer(1, 6 * mm)]

    header = [Paragraph(escape(c.label + (f' ({CURRENCY})' if c.kind == 'money' else '')), head)
              for c in rd.columns]
    data = [header]
    for row in rd.rows:
        data.append([Paragraph(escape(_fmt(c, row.get(c.key))),
                               small_r if c.kind in ('money', 'int') else small) for c in rd.columns])
    if not rd.rows:
        data.append([Paragraph('No records match the selected filters.', small)] + [''] * (len(rd.columns) - 1))
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F1F5F6')]),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.lightgrey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
    story.append(table)
    if rd.notes:
        story.append(Spacer(1, 6 * mm))
        for n in rd.notes:
            story.append(Paragraph(f'<i>{escape(n)}</i>', small))

    def footer(canvas, d):
        canvas.saveState()
        canvas.setFont('Helvetica', 7)
        canvas.drawString(14 * mm, 8 * mm, 'Pension Management System - confidential')
        canvas.drawRightString(page[0] - 14 * mm, 8 * mm, f'Page {d.page}')
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
