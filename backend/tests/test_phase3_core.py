import unittest
from datetime import date
from decimal import Decimal as D

from app.services.periods import month_bounds, months_between, missing_months, seed_window
from app.services.identifiers import membership_number, account_number, contribution_reference
from app.services.member_validation import validate_member, ValidationError

TODAY = date(2026, 12, 1)
VALID = {'first_name': 'Grace', 'last_name': "O'Neil-Kamau", 'dob': '1985-04-12',
         'national_id': 'ke-12345', 'email': 'Grace@Example.com', 'phone': '+254 712 345 678',
         'monthly_salary': '100000', 'employment_start_date': '2019-02-01', 'employer_id': 3}


class PeriodTests(unittest.TestCase):
    def test_month_bounds_handles_leap_years(self):
        self.assertEqual(month_bounds(2028, 2)[1], date(2028, 2, 29))
        self.assertEqual(month_bounds(2026, 2)[1], date(2026, 2, 28))
        self.assertEqual(month_bounds(2026, 12), (date(2026, 12, 1), date(2026, 12, 31)))

    def test_month_bounds_rejects_invalid(self):
        for y, m in ((2026, 0), (2026, 13), (1999, 5), ('2026', 5), (None, None)):
            with self.assertRaises(ValueError):
                month_bounds(y, m)

    def test_months_between_crosses_year(self):
        self.assertEqual(months_between((2026, 11), (2027, 2)),
                         [(2026, 11), (2026, 12), (2027, 1), (2027, 2)])

    def test_months_between_rejects_reversed(self):
        with self.assertRaises(ValueError):
            months_between((2026, 5), (2026, 4))

    def test_missing_months(self):
        have = {(2026, 1), (2026, 2), (2026, 4)}
        self.assertEqual(missing_months(have, (2026, 1), (2026, 5)), [(2026, 3), (2026, 5)])
        self.assertEqual(missing_months(have, (2026, 1), (2026, 2)), [])


class IdentifierTests(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(membership_number(7), 'M-00007')
        self.assertEqual(account_number(42), 'PA-000042')
        self.assertEqual(contribution_reference(5, 2026, 3), 'C005-202603')

    def test_reference_is_deterministic(self):
        self.assertEqual(contribution_reference(5, 2026, 3), contribution_reference(5, 2026, 3))
        self.assertNotEqual(contribution_reference(5, 2026, 3), contribution_reference(5, 2026, 4))


class MemberValidationTests(unittest.TestCase):
    def test_valid_payload_is_normalised(self):
        out = validate_member(VALID, TODAY)
        self.assertEqual(out['national_id'], 'KE-12345')
        self.assertEqual(out['email'], 'grace@example.com')
        self.assertEqual(out['monthly_salary'], D('100000.00'))
        self.assertEqual(out['dob'], date(1985, 4, 12))

    def test_reports_all_errors_at_once(self):
        with self.assertRaises(ValidationError) as cm:
            validate_member({'first_name': '', 'email': 'bad', 'monthly_salary': '-5'}, TODAY)
        self.assertTrue({'first_name', 'last_name', 'dob', 'national_id', 'email',
                         'monthly_salary'} <= set(cm.exception.errors))

    def test_age_limits(self):
        for dob in ('2010-01-01', '1940-01-01'):
            with self.assertRaises(ValidationError) as cm:
                validate_member({**VALID, 'dob': dob}, TODAY)
            self.assertIn('dob', cm.exception.errors)

    def test_exactly_18_today_is_allowed(self):
        validate_member({**VALID, 'dob': '2008-12-01'}, TODAY)
        with self.assertRaises(ValidationError):
            validate_member({**VALID, 'dob': '2008-12-02'}, TODAY)

    def test_bad_date_format_and_future_start(self):
        for key, val in (('dob', '12/04/1985'), ('employment_start_date', '2027-01-01')):
            with self.assertRaises(ValidationError) as cm:
                validate_member({**VALID, key: val}, TODAY)
            self.assertIn(key, cm.exception.errors)

    def test_zero_salary_and_junk_rejected(self):
        for bad in ('0', 'abc', '-1'):
            with self.assertRaises(ValidationError):
                validate_member({**VALID, 'monthly_salary': bad}, TODAY)

    def test_partial_allows_missing_required_fields(self):
        self.assertEqual(validate_member({'job_title': ' Clerk '}, TODAY, partial=True),
                         {'job_title': 'Clerk'})

    def test_name_injection_characters_rejected(self):
        with self.assertRaises(ValidationError):
            validate_member({**VALID, 'first_name': "Robert'); DROP TABLE members;--"}, TODAY)


class SeedWindowTests(unittest.TestCase):
    def test_ends_two_months_before_today(self):
        w = seed_window(date(2026, 12, 1))
        self.assertEqual((w[0], w[-1], len(w)), ((2026, 1), (2026, 10), 10))

    def test_crosses_year_boundary(self):
        w = seed_window(date(2027, 2, 10))
        self.assertEqual((w[0], w[-1]), ((2026, 3), (2026, 12)))
        w = seed_window(date(2027, 1, 5))
        self.assertEqual((w[0], w[-1]), ((2026, 2), (2026, 11)))


if __name__ == '__main__':
    unittest.main()
