import unittest
from datetime import datetime
from decimal import Decimal as D
from io import BytesIO

from openpyxl import load_workbook
from app.services.reporting.data import ReportData, Column
from app.services.reporting.render_xlsx import render_xlsx, safe_text
from app.services.reporting.render_pdf import render_pdf


def sample(rows=None, cols=None):
    return ReportData(
        title='Contribution Report', subtitle='Period: 2026-01 to 2026-03',
        columns=cols or [Column('ref', 'Reference'), Column('name', 'Member'),
                         Column('employee', 'Employee', 'money'), Column('employer', 'Employer', 'money'),
                         Column('count', 'Count', 'int')],
        rows=rows if rows is not None else [
            {'ref': 'C001-202601', 'name': 'Amina Wanjiru', 'employee': D('9000.00'),
             'employer': D('12000.00'), 'count': 1},
            {'ref': 'C002-202601', 'name': "O'Neil <b>&</b> Sons", 'employee': '1234567.89',
             'employer': '0.00', 'count': 2}],
        summary=[('Total employee', '1,243,567.89'), ('Records', '2')],
        notes=['Figures reflect verified records only.'], generated_by='officer@pms.demo',
        generated_at=datetime(2026, 12, 1, 9, 30))


class ExcelTests(unittest.TestCase):
    def load(self, rd):
        return load_workbook(BytesIO(render_xlsx(rd))).active

    def test_numbers_are_numeric_cells_with_format(self):
        ws = self.load(sample())
        hdr = next(r for r in ws.iter_rows() if r[0].value == 'Reference')[0].row
        self.assertEqual(ws.cell(hdr + 1, 3).value, 9000.0)
        self.assertEqual(ws.cell(hdr + 1, 3).number_format, '#,##0.00')
        self.assertEqual(ws.cell(hdr + 2, 3).value, 1234567.89)
        self.assertEqual(ws.cell(hdr + 1, 5).value, 1)

    def test_header_marks_currency_and_title(self):
        ws = self.load(sample())
        self.assertEqual(ws['A1'].value, 'Contribution Report')
        labels = [c.value for r in ws.iter_rows() for c in r]
        self.assertIn('Employee (KES)', labels)

    def test_formula_injection_neutralised(self):
        rd = sample(rows=[{'ref': '=HYPERLINK("http://evil")', 'name': '+cmd|calc', 'employee': 1,
                           'employer': 2, 'count': 1}])
        ws = self.load(rd)
        vals = [c.value for r in ws.iter_rows() for c in r if isinstance(c.value, str)]
        self.assertIn("'=HYPERLINK(\"http://evil\")", vals)
        self.assertFalse(any(v.startswith('=') for v in vals))
        self.assertEqual(safe_text('-1+1'), "'-1+1")
        self.assertEqual(safe_text('normal'), 'normal')

    def test_empty_report_ok(self):
        self.assertTrue(render_xlsx(sample(rows=[]))[:2] == b'PK')


class PdfTests(unittest.TestCase):
    def test_pdf_is_valid_and_non_trivial(self):
        out = render_pdf(sample())
        self.assertTrue(out.startswith(b'%PDF') and out.rstrip().endswith(b'%%EOF'))
        self.assertGreater(len(out), 1500)

    def test_special_characters_do_not_break_rendering(self):
        render_pdf(sample(rows=[{'ref': '<script>&', 'name': '</para><b>', 'employee': 1,
                                 'employer': 1, 'count': 1}]))

    def test_empty_and_wide_reports(self):
        render_pdf(sample(rows=[]))
        cols = [Column(f'c{i}', f'Col {i}') for i in range(9)]
        render_pdf(sample(rows=[{f'c{i}': i for i in range(9)}], cols=cols))

    def test_many_rows_paginate(self):
        import re
        rows = [{'ref': f'R{i}', 'name': 'X', 'employee': i, 'employer': i, 'count': i} for i in range(400)]
        pages = re.findall(rb'/Type\s*/Page(?!s)', render_pdf(sample(rows=rows)))
        self.assertGreater(len(pages), 3)


if __name__ == '__main__':
    unittest.main()
