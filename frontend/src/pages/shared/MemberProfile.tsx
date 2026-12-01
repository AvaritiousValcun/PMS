import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import KpiCard from '@/components/KpiCard';
import { formatMoney } from '@/lib/format';
import type { Member, MemberAccount, Contribution, Paginated, MemberMissingResponse } from '@/types/api';

const STATUS_CLASS: Record<string, string> = {
  verified: 'status-verified', pending: 'status-pending', rejected: 'status-urgent',
  active: 'status-active', inactive: 'status-inactive', retired: 'status-inactive', deceased: 'status-urgent',
};

interface Props {
  basePath: string; // where the back link points
  memberId?: number; // overrides the :id route param — used for a member viewing their own profile
  backLabel?: string;
}

const MemberProfile: React.FC<Props> = ({ basePath, memberId, backLabel = 'Back to members' }) => {
  const { id: routeId } = useParams<{ id: string }>();
  const id = memberId != null ? String(memberId) : routeId;
  const [member, setMember] = useState<Member | null>(null);
  const [account, setAccount] = useState<MemberAccount | null>(null);
  const [contributions, setContributions] = useState<Contribution[]>([]);
  const [missing, setMissing] = useState<MemberMissingResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    let active = true;
    setLoading(true);
    Promise.all([
      apiClient.get<Member>(`/members/${id}`),
      apiClient.get<MemberAccount>(`/members/${id}/account`),
      apiClient.get<Paginated<Contribution>>(`/members/${id}/contributions`, { params: { per_page: 12 } }),
      apiClient.get<MemberMissingResponse>(`/members/${id}/missing-contributions`),
    ])
      .then(([m, a, c, miss]) => {
        if (!active) return;
        setMember(m.data);
        setAccount(a.data);
        setContributions(c.data.items);
        setMissing(miss.data);
      })
      .catch((err) => active && setError(extractErrorMessage(err)))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [id]);

  if (loading) return <AppShell title="Member"><p className="text-sm text-[#6C8494]">Loading…</p></AppShell>;
  if (error || !member) {
    return (
      <AppShell title="Member">
        <div className="rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error ?? 'Member not found.'}</div>
        <Link to={basePath} className="mt-4 inline-block text-sm text-[#F3E308] hover:underline">← {backLabel}</Link>
      </AppShell>
    );
  }

  return (
    <AppShell title={member.full_name}>
      <Link to={basePath} className="mb-4 inline-block text-xs text-[#6C8494] hover:text-white">← {backLabel}</Link>

      <div className="mb-6 rounded-2xl border border-[#243C47] bg-gradient-to-br from-[#122028] to-[#0D161A] p-6">
        <span className={`status-pill ${STATUS_CLASS[member.status]}`}>● {member.status}</span>
        <h2 className="mt-3 font-display text-2xl font-semibold text-white">{member.full_name}</h2>
        <p className="mt-1 text-sm text-[#A0B4BE]">
          {member.membership_number} · {member.account_number ?? 'no account'} · {member.employer_name ?? 'No employer on file'}
        </p>
        <div className="mt-4 grid grid-cols-2 gap-x-8 gap-y-2 text-sm text-[#A0B4BE] sm:grid-cols-4">
          <div><span className="financial-label">DOB</span><p className="text-[#E8F2F6]">{member.dob}</p></div>
          <div><span className="financial-label">National ID</span><p className="text-[#E8F2F6]">{member.national_id}</p></div>
          <div><span className="financial-label">Email</span><p className="text-[#E8F2F6]">{member.email ?? '—'}</p></div>
          <div><span className="financial-label">Phone</span><p className="text-[#E8F2F6]">{member.phone ?? '—'}</p></div>
        </div>
      </div>

      {account && (
        <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
          <KpiCard label="Account balance" value={formatMoney(account.balance)} tone="positive" />
          <KpiCard label="Employee total" value={formatMoney(account.employee_total)} />
          <KpiCard label="Employer total" value={formatMoney(account.employer_total)} />
          <KpiCard
            label="Missing periods"
            value={String(missing?.missing.length ?? 0)}
            tone={(missing?.missing.length ?? 0) > 0 ? 'warning' : 'positive'}
          />
        </div>
      )}
      <p className="mb-6 -mt-3 text-[11px] text-[#6C8494]">{account?.basis}</p>

      <div className="chart-wrap">
        <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Recent contributions</p>
        <table className="data-table">
          <thead>
            <tr><th>Period</th><th>Employee</th><th>Employer</th><th>Total</th><th>Status</th><th>Reference</th></tr>
          </thead>
          <tbody>
            {contributions.length === 0 && (
              <tr><td colSpan={6} className="text-center text-[#6C8494]">No contributions recorded yet.</td></tr>
            )}
            {contributions.map((c) => (
              <tr key={c.id}>
                <td>{c.period_start.slice(0, 7)}</td>
                <td>{formatMoney(c.employee_amount)}</td>
                <td>{formatMoney(c.employer_amount)}</td>
                <td>{formatMoney(c.total_amount)}</td>
                <td><span className={`status-pill ${STATUS_CLASS[c.status]}`}>{c.status}</span></td>
                <td className="text-[#6C8494]">{c.reference_code}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {missing && missing.missing.length > 0 && (
        <p className="mt-3 text-xs text-amber-400">
          Missing periods ({missing.from} to {missing.to}): {missing.missing.slice(0, 12).join(', ')}
          {missing.missing.length > 12 && ` and ${missing.missing.length - 12} more`}
        </p>
      )}
    </AppShell>
  );
};

export default MemberProfile;
