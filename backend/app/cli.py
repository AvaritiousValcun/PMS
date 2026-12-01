"""`flask seed` loads roles, pension rules and SYNTHETIC demo data."""
import os
import click
from datetime import date, datetime, time
from decimal import Decimal
from . import db
from .models import (Role, User, UserRole, Employer, Member, PensionAccount,
                     Contribution, PensionRule)
from .services.contribution_service import verify_contribution
from .services.periods import month_bounds, seed_window
from .models import Transaction

ROLES = {
    'admin': 'System administrator', 'officer': 'Pension officer',
    'member': 'Pension member', 'auditor': 'Auditor (read-only)',
}
RULES = [
    ('employee_contribution_rate', '0.075', 'Employee share of monthly salary'),
    ('employer_contribution_rate', '0.100', 'Employer share of monthly salary'),
    ('normal_retirement_age', '60', 'Age at which benefits are projected'),
    ('default_annual_return', '0.07', 'Default simulated annual return'),
    ('annuity_rate', '0.06', 'Annual rate used when drawing down the pot'),
    ('default_payout_years', '20', 'Years over which the pot is drawn down'),
    ('annual_interest_rate', '0.08', 'Annual interest credited to member balances (applied monthly)'),
]
SEED_MONTHS = 10     # verified history; the most recent seeded month is left pending for one member
DEMO_USERS = [
    ('admin@pms.demo', 'admin'), ('officer@pms.demo', 'officer'),
    ('auditor@pms.demo', 'auditor'),
]
DEMO_MEMBERS = [
    ('Amina', 'Wanjiru', date(1988, 3, 14), 120000), ('Brian', 'Otieno', date(1979, 11, 2), 185000),
    ('Chloe', 'Mwangi', date(1992, 7, 21), 95000), ('Daniel', 'Kiptoo', date(1975, 1, 30), 240000),
    ('Esther', 'Achieng', date(1985, 9, 9), 150000),
]


def register_cli(app):
    @app.cli.command('seed')
    def seed():
        if Role.query.first():
            click.echo('Database already seeded - nothing to do.')
            return
        pwd = os.getenv('SEED_DEMO_PASSWORD')
        if not pwd:
            if os.getenv('PMS_ENV') == 'production':
                raise click.ClickException('Set SEED_DEMO_PASSWORD before seeding in production.')
            pwd = 'Demo@12345'  # development convenience only
        roles = {}
        for name, desc in ROLES.items():
            roles[name] = Role(name=name, description=desc)
            db.session.add(roles[name])
        for k, v, d in RULES:
            db.session.add(PensionRule(key=k, value=v, description=d))

        def make_user(email, role):
            u = User(email=email, status='active',
                     must_change_password=os.getenv('SEED_FORCE_PASSWORD_CHANGE') == '1')
            u.set_password(pwd)
            db.session.add(u)
            db.session.flush()
            db.session.add(UserRole(user_id=u.id, role_id=roles[role].id))
            return u

        users = {role: make_user(e, role) for e, role in DEMO_USERS}
        employer = Employer(name='Demo Manufacturing Ltd', registration_number='DEMO-0001',
                            contact_email='hr@demo-manufacturing.test')
        db.session.add(employer)
        db.session.flush()

        officer_id = users['officer'].id
        months = seed_window(date.today(), SEED_MONTHS)   # history is relative to today
        seed_start = month_bounds(*months[0])[0]          # members 'joined' when it begins
        rates = {k: Decimal(v) for k, v, _ in RULES}          # one source of truth for the rates
        for i, (first, last, dob, salary) in enumerate(DEMO_MEMBERS, start=1):
            mu = make_user(f'{first.lower()}@pms.demo', 'member')
            m = Member(membership_number=f'M-{i:05d}', user_id=mu.id, employer_id=employer.id,
                       first_name=first, last_name=last, dob=dob, national_id=f'DEMO-ID-{i:04d}',
                       email=mu.email, monthly_salary=salary, job_title='Staff',
                       employment_start_date=seed_start)
            db.session.add(m)
            db.session.flush()
            acct = PensionAccount(member_id=m.id, account_number=f'PA-{i:06d}')
            db.session.add(acct)
            db.session.flush()
            sal = Decimal(salary)
            for k, (year, month) in enumerate(months):
                start, end = month_bounds(year, month)
                paid_on = date(year, month, 28)
                c = Contribution(
                    account_id=acct.id, employer_id=employer.id, contribution_date=paid_on,
                    period_start=start, period_end=end,
                    employee_amount=(sal * rates['employee_contribution_rate']).quantize(Decimal('0.01')),
                    employer_amount=(sal * rates['employer_contribution_rate']).quantize(Decimal('0.01')),
                    reference_code=f'C{i:03d}-{year}{month:02d}', recorded_by=officer_id)
                db.session.add(c)
                db.session.flush()
                if i == 3 and k == len(months) - 1:      # leave one pending for the officer queue
                    continue
                verify_contribution(c.id, officer_id)
                # post on the contribution date so statements and interest see real history
                posted = datetime.combine(paid_on, time(12))
                Transaction.query.filter_by(contribution_id=c.id).update({'posted_at': posted})
                c.verified_at = posted
        db.session.commit()
        click.echo(f'Seeded demo data. Demo password: {pwd} (synthetic data only).')
