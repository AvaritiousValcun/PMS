import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatMoney } from '@/lib/format';
import { useAuth } from '@/store/AuthContext';
import type { Contribution, Paginated } from '@/types/api';

const STATUS_CLASS: Record<string, string> = { verified: 'status-verified', pending: 'status-pending', rejected: 'status-urgent' };
const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';

// Members have no `contributions:read` permission, so this reads their own
// history via /members/{id}/contributions (self:read), not /contributions.
const MemberContributionsPage: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<Paginated<Contribution> | null>(null);
  const [status, setStatus] = useState('');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user?.member_id) {
      setLoading(false);
      setError('No member profile is linked to this login.');
      return;
    }
    setLoading(true);
    const params: Record<string, string | number> = { page, per_page: 15 };
    if (status) params.status = status;
    apiClient
      .get<Paginated<Contribution>>(`/members/${user.member_id}/contributions`, { params })
      .then(({ data }) => setData(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [page, status, user?.member_id]);

  return (
    <AppShell title="My Contributions">
      <div className="mb-4 flex flex-wrap items-end gap-3">
        <div>
          <label className={labelClass}>Status</label>
          <select className={inputClass} value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}>
            <option value="">All</option>
            <option value="pending">Pending</option>
            <option value="verified">Verified</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
      </div>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      <div className="chart-wrap">
        <table className="data-table">
          <thead><tr><th>Reference</th><th>Period</th><th>Employee</th><th>Employer</th><th>Total</th><th>Status</th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={6} className="text-center text-[#6C8494]">Loading…</td></tr>}
            {!loading && data?.items.length === 0 && (
              <tr><td colSpan={6} className="text-center text-[#6C8494]">No contributions recorded yet.</td></tr>
            )}
            {!loading && data?.items.map((c) => (
              <tr key={c.id}>
                <td className="text-[#6C8494]">{c.reference_code}</td>
                <td>{c.period_start.slice(0, 7)}</td>
                <td>{formatMoney(c.employee_amount)}</td>
                <td>{formatMoney(c.employer_amount)}</td>
                <td>{formatMoney(c.total_amount)}</td>
                <td><span className={`status-pill ${STATUS_CLASS[c.status]}`}>{c.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
        {data && data.pages > 1 && (
          <div className="mt-4 flex items-center justify-between text-xs text-[#6C8494]">
            <span>Page {data.page} of {data.pages} — {data.total} record(s)</span>
            <div className="flex gap-2">
              <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="rounded-lg border border-[#243C47] px-3 py-1 disabled:opacity-40">Prev</button>
              <button disabled={page >= data.pages} onClick={() => setPage((p) => p + 1)} className="rounded-lg border border-[#243C47] px-3 py-1 disabled:opacity-40">Next</button>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
};

export default MemberContributionsPage;
