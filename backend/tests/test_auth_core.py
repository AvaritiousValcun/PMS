import unittest
from app.auth.tokens import create_token, decode_token, TokenError
from app.auth.permissions import has_permission, can_access_member, permissions_for
from app.services.validators import validate_email, validate_password

SECRET = 'unit-test-secret'


class TokenTests(unittest.TestCase):
    def test_round_trip(self):
        t = create_token(7, ['officer'], SECRET)
        c = decode_token(t, SECRET)
        self.assertEqual((c['sub'], c['roles']), ('7', ['officer']))

    def test_expired_token_rejected(self):
        t = create_token(1, ['admin'], SECRET, expires_in=60, now=1_000_000)
        with self.assertRaises(TokenError):
            decode_token(t, SECRET)

    def test_wrong_secret_rejected(self):
        with self.assertRaises(TokenError):
            decode_token(create_token(1, [], SECRET), 'other-secret')

    def test_tampered_token_rejected(self):
        t = create_token(1, ['member'], SECRET)
        with self.assertRaises(TokenError):
            decode_token(t[:-3] + 'abc', SECRET)

    def test_garbage_rejected(self):
        with self.assertRaises(TokenError):
            decode_token('not-a-jwt', SECRET)


class PermissionMatrix(unittest.TestCase):
    def test_auditor_is_read_only(self):
        for p in ('contributions:write', 'contributions:verify', 'members:write',
                  'users:manage', 'employers:write'):
            self.assertFalse(has_permission(['auditor'], p), p)
        for p in ('contributions:read', 'transactions:read', 'audit:view'):
            self.assertTrue(has_permission(['auditor'], p), p)

    def test_admin_cannot_touch_financial_records(self):
        for p in ('contributions:write', 'contributions:verify'):
            self.assertFalse(has_permission(['admin'], p), p)
        self.assertTrue(has_permission(['admin'], 'users:manage'))

    def test_only_officer_verifies_contributions(self):
        for role in ('admin', 'auditor', 'member'):
            self.assertFalse(has_permission([role], 'contributions:verify'), role)
        self.assertTrue(has_permission(['officer'], 'contributions:verify'))

    def test_member_has_no_staff_permissions(self):
        perms = permissions_for(['member'])
        self.assertFalse({'members:read', 'users:manage', 'audit:view',
                          'contributions:read'} & perms)
        self.assertIn('ai:use', perms)

    def test_unknown_role_has_nothing(self):
        self.assertEqual(permissions_for(['hacker']), set())

    def test_member_can_only_access_own_record(self):
        self.assertTrue(can_access_member(['member'], 5, 5))
        self.assertFalse(can_access_member(['member'], 5, 6))
        self.assertFalse(can_access_member(['member'], None, 6))

    def test_staff_can_access_any_member(self):
        for role in ('officer', 'auditor', 'admin'):
            self.assertTrue(can_access_member([role], None, 99), role)


class ValidatorTests(unittest.TestCase):
    def test_email_normalised(self):
        self.assertEqual(validate_email('  A@B.com '), 'a@b.com')

    def test_bad_emails(self):
        for e in ('', None, 'nope', 'a@b', 'a b@c.com'):
            with self.assertRaises(ValueError):
                validate_email(e)

    def test_password_rules(self):
        validate_password('Str0ngPassw')
        for bad in ('short1A', 'alllowercase1', 'ALLUPPERCASE1', 'NoDigitsHereAtAll', None):
            with self.assertRaises(ValueError):
                validate_password(bad)


if __name__ == '__main__':
    unittest.main()
