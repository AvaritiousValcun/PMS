import unittest
from datetime import date, datetime
from decimal import Decimal as D

from app.services.projection_inputs import age_on, years_to_retirement
from app.services.rule_validation import validate_rule
from app.services.ledger import running_balance
from app.services.dashboard_calc import bucket_by_month, last_n_months, reconcile


class ProjectionInputTests(unittest.TestCase):
    def test_age_birthday_boundary(self):
        self.assertEqual(age_on(date(1990, 12, 2), date(2026, 12, 1)), 35)
        self.assertEqual(age_on(date(1990, 12, 1), date(2026, 12, 1)), 36)

    def test_years_to_retirement(self):
        self.assertEqual(years_to_retirement(date(1990, 6, 1), date(2026, 12, 1), 60), 24)

    def test_already_retired_is_zero(self):
        self.assertEqual(years_to_retirement(date(1950, 1, 1), date(2026, 12, 1), 60), 0)


class RuleValidationTests(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(validate_rule('normal_retirement_age', '62'), '62')
        self.assertEqual(validate_rule('employee_contribution_rate', '0.0800'), '0.08')
        self.assertEqual(validate_rule('default_annual_return', 0), '0')

    def test_out_of_range(self):
        for k, v in (('normal_retirement_age', 30), ('normal_retirement_age', 90),
                     ('employer_contribution_rate', '0.9'), ('default_annual_return', '-0.1'),
                     ('default_payout_years', 0)):
            with self.assertRaises(ValueError):
                validate_rule(k, v)

    def test_non_numeric_and_nan(self):
        for v in ('abc', 'NaN', 'Infinity', ''):
            with self.assertRaises(ValueError):
                validate_rule('annuity_rate', v)

    def test_integer_rules_reject_fractions(self):
        with self.assertRaises(ValueError):
            validate_rule('normal_retirement_age', '60.5')

    def test_unknown_key(self):
        with self.assertRaises(ValueError):
            validate_rule('secret_backdoor', '1')


class DashboardCalcTests(unittest.TestCase):
    def test_last_n_months_crosses_year(self):
        self.assertEqual(last_n_months((2026, 2), 4),
                         [(2025, 11), (2025, 12), (2026, 1), (2026, 2)])
        self.assertEqual(len(last_n_months((2026, 12), 12)), 12)

    def test_bucket_sums_and_zero_fills(self):
        rows = [(datetime(2026, 10, 5), 'employee', D('100.50')),
                (datetime(2026, 10, 9), 'employer', D('200.25')),
                (datetime(2026, 8, 1), 'employee', D('10')),
                (datetime(2024, 1, 1), 'employee', D('999')),      # outside window
                (datetime(2026, 10, 9), 'adjustment', D('50'))]    # not a contribution
        b = bucket_by_month(rows, (2026, 10), 3)
        self.assertEqual([x['month'] for x in b], ['2026-08', '2026-09', '2026-10'])
        self.assertEqual(b[0]['total'], '10.00')
        self.assertEqual(b[1]['total'], '0.00')
        self.assertEqual((b[2]['employee'], b[2]['employer'], b[2]['total']),
                         ('100.50', '200.25', '300.75'))

    def test_reconcile_balanced(self):
        self.assertEqual(reconcile('1000.00', '1000.00', 0, 0)['status'], 'balanced')

    def test_reconcile_detects_each_problem(self):
        self.assertEqual(reconcile('1000.00', '900.00', 0, 0)['difference'], '100.00')
        for args in (('1000', '900', 0, 0), ('1000', '1000', 1, 0), ('1000', '1000', 0, 2)):
            self.assertEqual(reconcile(*args)['status'], 'discrepancy', args)


class RunningBalanceTests(unittest.TestCase):
    def test_running_balance(self):
        self.assertEqual(running_balance('100.00', ['50.00', '-20.00', '0.01']),
                         [D('150.00'), D('130.00'), D('130.01')])

    def test_empty(self):
        self.assertEqual(running_balance(0, []), [])


if __name__ == '__main__':
    unittest.main()
