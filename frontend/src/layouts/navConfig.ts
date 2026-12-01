import type { Role } from '@/types/api';

export interface NavItem {
  label: string;
  path: string;
  end?: boolean;
}

// Centralised per-role navigation. Keeping this in one place means Topbar and
// any future mobile nav stay in sync, and adding a module (e.g. Rules) is a
// one-line change.
export const NAV_BY_ROLE: Record<Role, NavItem[]> = {
  admin: [
    { label: 'Overview', path: '/admin', end: true },
    { label: 'Members', path: '/admin/members' },
    { label: 'Claims', path: '/admin/claims' },
    { label: 'Interest', path: '/admin/interest' },
    { label: 'Rules', path: '/admin/rules' },
    { label: 'Users', path: '/admin/users' },
    { label: 'Audit Logs', path: '/admin/audit-logs' },
  ],
  officer: [
    { label: 'Overview', path: '/officer', end: true },
    { label: 'Members', path: '/officer/members' },
    { label: 'Contributions', path: '/officer/contributions' },
    { label: 'Claims', path: '/officer/claims' },
    { label: 'Employers', path: '/officer/employers' },
    { label: 'Calculator', path: '/officer/calculator' },
    { label: 'Reports', path: '/officer/reports' },
  ],
  auditor: [
    { label: 'Overview', path: '/auditor', end: true },
    { label: 'Contributions', path: '/auditor/contributions' },
    { label: 'Claims', path: '/auditor/claims' },
    { label: 'Audit Logs', path: '/auditor/audit-logs' },
    { label: 'Reports', path: '/auditor/reports' },
  ],
  member: [
    { label: 'Overview', path: '/member', end: true },
    { label: 'My Profile', path: '/member/profile' },
    { label: 'Contributions', path: '/member/contributions' },
    { label: 'Beneficiaries', path: '/member/beneficiaries' },
    { label: 'Calculator', path: '/member/calculator' },
    { label: 'Statements', path: '/member/reports' },
    { label: 'Assistant', path: '/member/assistant' },
  ],
};

export const ROLE_TITLE: Record<Role, string> = {
  admin: 'Administrator',
  officer: 'Pension Officer',
  auditor: 'Auditor',
  member: 'Member',
};
