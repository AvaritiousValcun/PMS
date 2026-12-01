import unittest
from decimal import Decimal as D

from app.services.pension_calculator import project, future_value, monthly_drawdown
from app.services.ledger import derive_balance, contribution_postings, split_totals


class CalculatorKnownValues(unittest.TestCase):
    def test_zero_return_is_simple_sum(self):
        r = project(1000, 300, 200, 1)           # 1000 + 500*12
        self.assertEqual(r.projected_balance, D('7000.00'))
        self.assertEqual(r.investment_growth, D('0.00'))
        self.assertEqual(r.employee_future_contributions, D('3600.00'))
        self.assertEqual(r.employer_future_contributions, D('2400.00'))

    def test_annuity_future_value_12_percent_one_year(self):
        # i = 1%/month, 100/month for 12 months -> 100 * 12.682503013... = 1268.25
        r = project(0, 60, 40, 1, annual_return='0.12')
        self.assertEqual(r.projected_balance, D('1268.25'))

    def test_lump_sum_plus_contributions(self):
        # 1000 * 1.01^12 = 1126.83 ; plus 1268.25 -> 2395.08
        r = project(1000, 60, 40, 1, annual_return='0.12')
        self.assertEqual(r.projected_balance, D('2395.08'))

    def test_standard_loan_table_value(self):
        # 100,000 over 20 years at 6% -> 716.43 per month (textbook value)
        self.assertEqual(monthly_drawdown(D(100000), D('0.06'), 20).quantize(D('0.01')),
                         D('716.43'))

    def test_zero_rate_drawdown(self):
        r = project(120000, 0, 0, 0, annual_return=0, payout_years=20, annuity_rate=0)
        self.assertEqual(r.estimated_monthly_benefit, D('500.00'))

    def test_schedule_ends_at_projected_balance(self):
        r = project(5000, 100, 150, 10, annual_return='0.07')
        self.assertEqual(len(r.schedule), 11)
        self.assertEqual(r.schedule[0].balance, D('5000.00'))
        self.assertEqual(r.schedule[-1].balance, r.projected_balance)

    def test_growth_plus_paid_in_equals_balance(self):
        r = project(2500, 120, 180, 25, annual_return='0.065')
        paid_in = r.current_balance + r.total_future_contributions
        self.assertEqual(paid_in + r.investment_growth, r.projected_balance)

    def test_no_float_artifacts(self):
        self.assertIsInstance(project(1, 1, 1, 1).projected_balance, D)

    def test_explanation_and_disclaimer_present(self):
        r = project(0, 10, 10, 5, annual_return='0.05')
        self.assertTrue(len(r.explanation) >= 6)
        self.assertIn('not a guaranteed', r.disclaimer)


class CalculatorValidation(unittest.TestCase):
    def test_rejects_negative_money(self):
        with self.assertRaises(ValueError):
            project(-1, 10, 10, 5)
        with self.assertRaises(ValueError):
            project(0, -10, 10, 5)

    def test_rejects_unreasonable_rate(self):
        with self.assertRaises(ValueError):
            project(0, 10, 10, 5, annual_return='0.5')

    def test_rejects_bad_years(self):
        for yrs in (-1, 61, 5.5):
            with self.assertRaises(ValueError):
                project(0, 10, 10, yrs)

    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            project('abc', 10, 10, 5)


class LedgerTests(unittest.TestCase):
    def test_balance_is_sum_of_signed_amounts(self):
        self.assertEqual(derive_balance(['100.10', '200.20', '-50.05']), D('250.25'))

    def test_empty_ledger_is_zero(self):
        self.assertEqual(derive_balance([]), D('0.00'))

    def test_postings_split_employee_employer(self):
        self.assertEqual(contribution_postings('5000', '7500'),
                         [('employee', D('5000.00')), ('employer', D('7500.00'))])

    def test_postings_skip_zero_portion(self):
        self.assertEqual(contribution_postings('0', '100'), [('employer', D('100.00'))])

    def test_postings_reject_invalid(self):
        for args in (('-1', '10'), ('0', '0')):
            with self.assertRaises(ValueError):
                contribution_postings(*args)

    def test_split_totals(self):
        t = split_totals([('employee', '10.00'), ('employer', '15.50'), ('adjustment', '-2.00')])
        self.assertEqual((t['employee'], t['employer'], t['total']),
                         (D('10.00'), D('15.50'), D('23.50')))


if __name__ == '__main__':
    unittest.main()
