import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import { useAuth } from '@/store/AuthContext';
import AppShell from '@/layouts/AppShell';
import KpiCard from '@/components/KpiCard';
import { formatMoney } from '@/lib/format';
import type { OfficerDashboard as OfficerDashboardData } from '@/types/api';

const OfficerDashboard: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<OfficerDashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiClient
      .get<OfficerDashboardData>('/dashboard')
      .then(({ data }) => active && setData(data))
      .catch((err) => active && setError(extractErrorMessage(err)))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  return (
    <AppShell title="Overview">
      <div className="mb-6 rounded-2xl border border-[#243C47] bg-gradient-to-br from-[#122028] to-[#0D161A] p-6 sm:p-8">
        <span className="status-pill border-[#F3E308]/40 bg-[#F3E308]/10 text-[#F3E308]">
          ● Welcome, {user?.full_name || user?.email}
        </span>
        <h2 className="mt-4 font-display text-3xl font-semibold leading-tight text-white sm:text-4xl">
          Registrations and contributions, ready for review.
        </h2>
        <p className="mt-3 max-w-2xl text-sm text-[#A0B4BE]">
          {data ? `${data.pending_contributions.count} contribution record(s) are waiting on verification.` : '…'}
        </p>
      </div>

      {error && <div className="mb-6 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {loading ? (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="kpi-card h-24 animate-pulse" />
          ))}
        </div>
      ) : data ? (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            <KpiCard label="Total members" value={String(data.member_stats.total)} />
            <KpiCard label="Pending contributions" value={String(data.pending_contributions.count)} tone="warning" />
            <KpiCard label="Verified this period" value={String(data.contribution_summary.verified_count)} tone="positive" />
            <KpiCard label="Members missing a record" value={String(data.contribution_summary.members_missing)} tone={data.contribution_summary.members_missing > 0 ? 'danger' : 'default'} />
          </div>

          <div className="mt-6 chart-wrap">
            <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">
              Pending contributions ({data.contribution_summary.period})
            </p>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Member / Account</th>
                  <th>Period</th>
                  <th>Employee</th>
                  <th>Employer</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {data.pending_contributions.items.map((c: any) => (
                  <tr key={c.id}>
                    <td>
                      {c.member_name} <span className="text-[#6C8494]">({c.membership_number})</span>
                    </td>
                    <td>{c.period_start?.slice(0, 7)}</td>
                    <td>{formatMoney(c.employee_amount)}</td>
                    <td>{formatMoney(c.employer_amount)}</td>
                    <td>
                      <span className="status-pill status-pending">{c.status}</span>
                    </td>
                  </tr>
                ))}
                {data.pending_contributions.items.length === 0 && (
                  <tr>
                    <td colSpan={5} className="text-center text-[#6C8494]">
                      Nothing pending — all caught up.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </>
      ) : null}
    </AppShell>
  );
};

export default OfficerDashboard;
