"""Pure-logic tests for benefit exit and interest rules (no database)."""
import unittest
from datetime import date
from decimal import Decimal as D

from app.services.benefit_rules import (BenefitError, age_on, allocate, check_eligibility,
                                        check_share_total, parse_share)
from app.services.interest_calc import interest_reference, monthly_interest
from app.services.ledger import split_totals, LEDGER_SOURCES


class EligibilityTests(unittest.TestCase):
    def test_age_on_birthday_boundary(self):
        self.assertEqual(age_on(date(1966, 12, 2), date(2026, 12, 1)), 59)
        self.assertEqual(age_on(date(1966, 12, 1), date(2026, 12, 1)), 60)

    def test_retirement_needs_retirement_age(self):
        with self.assertRaises(BenefitError):
            check_eligibility('retirement', date(1980, 1, 1), 60, date(2026, 12, 1))
        check_eligibility('retirement', date(1966, 12, 1), 60, date(2026, 12, 1))

    def test_death_claim_has_no_age_limit(self):
        check_eligibility('death', date(1995, 5, 5), 60, date(2026, 12, 1))

    def test_unknown_type_rejected(self):
        with self.assertRaises(BenefitError) as cm:
            check_eligibility('early', date(1960, 1, 1), 60, date(2026, 12, 1))
        self.assertEqual(cm.exception.status, 400)


class ShareTests(unittest.TestCase):
    def test_parse_share_bounds(self):
        self.assertEqual(parse_share('33.333'), D('33.33'))
        for bad in (0, -5, 100.01, 'abc', None, 'nan'):
            with self.assertRaises(BenefitError):
                parse_share(bad)

    def test_total_cannot_exceed_100(self):
        check_share_total([D('60.00')], D('40.00'))
        with self.assertRaises(BenefitError):
            check_share_total([D('60.00')], D('40.01'))


class AllocateTests(unittest.TestCase):
    def test_parts_always_sum_exactly(self):
        for amount in ('100.00', '100.01', '99999.99', '0.05'):
            parts = allocate(amount, [('a', '33.33'), ('b', '33.33'), ('c', '33.34')])
            self.assertEqual(sum(p[2] for p in parts), D(amount))

    def test_even_split(self):
        self.assertEqual([p[2] for p in allocate('1000.00', [('a', '50'), ('b', '50')])],
                         [D('500.00'), D('500.00')])

    def test_uneven_split(self):
        self.assertEqual([p[2] for p in allocate('1000.00', [('a', '70'), ('b', '30')])],
                         [D('700.00'), D('300.00')])

    def test_shares_must_total_100(self):
        with self.assertRaises(BenefitError):
            allocate('1000.00', [('a', '50'), ('b', '40')])


class InterestTests(unittest.TestCase):
    def test_monthly_interest_known_values(self):
        self.assertEqual(monthly_interest('120000.00', '0.08'), D('800.00'))
        self.assertEqual(monthly_interest('100000.00', '0.07'), D('583.33'))   # 583.333...
        self.assertEqual(monthly_interest('0', '0.08'), D('0.00'))

    def test_rounds_half_up(self):
        self.assertEqual(monthly_interest('1.50', '0.04'), D('0.01'))          # 0.005 -> 0.01

    def test_reference_is_deterministic_per_account_month(self):
        self.assertEqual(interest_reference(7, 2026, 3), 'INT-000007-202603')
        self.assertNotEqual(interest_reference(7, 2026, 3), interest_reference(7, 2026, 4))


class LedgerTotalsTests(unittest.TestCase):
    def test_new_sources_included_and_withdrawal_nets_to_zero(self):
        rows = [('employee', D('75.00')), ('employer', D('100.00')),
                ('interest', D('5.00')), ('benefit', D('-180.00'))]
        t = split_totals(rows)
        self.assertEqual(t['interest'], D('5.00'))
        self.assertEqual(t['benefit'], D('-180.00'))
        self.assertEqual(t['total'], D('0.00'))
        self.assertEqual(set(LEDGER_SOURCES) | {'total'}, set(t))


if __name__ == '__main__':
    unittest.main()
