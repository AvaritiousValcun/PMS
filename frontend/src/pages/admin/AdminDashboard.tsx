import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import { useAuth } from '@/store/AuthContext';
import AppShell from '@/layouts/AppShell';
import KpiCard from '@/components/KpiCard';
import TrendChart from '@/components/TrendChart';
import { formatMoney, formatDateTime } from '@/lib/format';
import type { AdminDashboard as AdminDashboardData } from '@/types/api';

const AdminDashboard: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<AdminDashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiClient
      .get<AdminDashboardData>('/dashboard')
      .then(({ data }) => active && setData(data))
      .catch((err) => active && setError(extractErrorMessage(err)))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  return (
    <AppShell title="Overview">
      {/* Hero banner — welcome strip + headline, in the style of the reference command portal */}
      <div className="mb-6 rounded-2xl border border-[#243C47] bg-gradient-to-br from-[#122028] to-[#0D161A] p-6 sm:p-8">
        <span className="status-pill border-[#F3E308]/40 bg-[#F3E308]/10 text-[#F3E308]">
          ● Welcome, {user?.full_name || user?.email} · {data ? `${data.members.total} members` : '…'}
        </span>
        <h2 className="mt-4 font-display text-3xl font-semibold leading-tight text-white sm:text-4xl">
          A complete view of the scheme, as it stands today.
        </h2>
        <p className="mt-3 max-w-2xl text-sm text-[#A0B4BE]">
          Member totals, contribution flow and recent system activity, pulled live from the database.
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
            <KpiCard label="Total members" value={String(data.members.total)} hint={`${data.members.active} active · ${data.members.inactive} inactive`} />
            <KpiCard label="Registered users" value={String(data.users.total)} hint={`${data.users.active} active`} />
            <KpiCard label="Employers" value={String(data.employers)} />
            <KpiCard label="Total pension assets" value={formatMoney(data.totals.total_assets)} tone="positive" />
          </div>

          <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <TrendChart data={data.monthly_trend} title="Contributions — last 12 months" />
            </div>
            <div className="chart-wrap">
              <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Contribution split</p>
              <div className="space-y-3">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-[#A0B4BE]">Employee</span>
                  <span className="financial-value !text-base">{formatMoney(data.totals.employee_contributions)}</span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-[#A0B4BE]">Employer</span>
                  <span className="financial-value !text-base">{formatMoney(data.totals.employer_contributions)}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-6 chart-wrap">
            <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Recent system activity</p>
            <table className="data-table">
              <thead>
                <tr>
                  <th>When</th>
                  <th>User</th>
                  <th>Action</th>
                  <th>Entity</th>
                </tr>
              </thead>
              <tbody>
                {data.recent_activity.map((a, i) => (
                  <tr key={i}>
                    <td>{formatDateTime(a.timestamp)}</td>
                    <td>{a.user_email ?? 'system'}</td>
                    <td className="capitalize">{a.action.replace(/_/g, ' ')}</td>
                    <td className="capitalize">
                      {a.entity_type}
                      {a.entity_id ? ` #${a.entity_id}` : ''}
                    </td>
                  </tr>
                ))}
                {data.recent_activity.length === 0 && (
                  <tr>
                    <td colSpan={4} className="text-center text-[#6C8494]">
                      No activity recorded yet.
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

export default AdminDashboard;
