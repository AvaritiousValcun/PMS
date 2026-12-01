import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import { useAuth } from '@/store/AuthContext';
import AppShell from '@/layouts/AppShell';
import KpiCard from '@/components/KpiCard';
import TrendChart from '@/components/TrendChart';
import { formatMoney } from '@/lib/format';
import type { AuditorDashboard as AuditorDashboardData } from '@/types/api';

const AuditorDashboard: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<AuditorDashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiClient
      .get<AuditorDashboardData>('/dashboard')
      .then(({ data }) => active && setData(data))
      .catch((err) => active && setError(extractErrorMessage(err)))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  const balanced = data?.reconciliation?.is_balanced;
  // (reconciliation now also carries `status`/`verified_without_postings`/`orphan_postings`
  // — see DATABASE_SCHEMA.md / dashboard_calc.reconcile — kept for backend-side tests)

  return (
    <AppShell title="Overview">
      <div className="mb-6 rounded-2xl border border-[#243C47] bg-gradient-to-br from-[#122028] to-[#0D161A] p-6 sm:p-8">
        <span
          className={`status-pill ${balanced === false ? 'status-urgent' : 'border-[#F3E308]/40 bg-[#F3E308]/10 text-[#F3E308]'}`}
        >
          ● {balanced === false ? 'Reconciliation difference found' : 'Ledger reconciled'}
        </span>
        <h2 className="mt-4 font-display text-3xl font-semibold leading-tight text-white sm:text-4xl">
          Financial integrity, at a glance.
        </h2>
        <p className="mt-3 max-w-2xl text-sm text-[#A0B4BE]">Welcome, {user?.full_name || user?.email}.</p>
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
            <KpiCard label="Verified total" value={formatMoney(data.reconciliation.verified_total)} />
            <KpiCard label="Ledger total" value={formatMoney(data.reconciliation.ledger_total)} />
            <KpiCard
              label="Unposted verified records"
              value={String(data.reconciliation.unposted_verified_count)}
              tone={data.reconciliation.unposted_verified_count > 0 ? 'danger' : 'positive'}
            />
            <KpiCard
              label="Orphan transactions"
              value={String(data.reconciliation.orphan_transaction_count)}
              tone={data.reconciliation.orphan_transaction_count > 0 ? 'danger' : 'positive'}
            />
          </div>

          <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <TrendChart data={data.monthly_trend} title="Contributions — last 12 months" />
            </div>
            <div className="chart-wrap">
              <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Activity, last 30 days</p>
              <div className="space-y-2">
                {data.audit_activity_30d.map((a) => (
                  <div key={a.action} className="flex items-center justify-between text-sm">
                    <span className="capitalize text-[#A0B4BE]">{a.action.replace(/_/g, ' ')}</span>
                    <span className="font-semibold text-[#E8F2F6]">{a.count}</span>
                  </div>
                ))}
                {data.audit_activity_30d.length === 0 && <p className="text-xs text-[#6C8494]">No recent activity.</p>}
              </div>
            </div>
          </div>

          <div className="mt-6 chart-wrap">
            <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Contribution status breakdown</p>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Status</th>
                  <th>Count</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                {data.contribution_status.map((s) => (
                  <tr key={s.status}>
                    <td className="capitalize">
                      <span
                        className={`status-pill ${
                          s.status === 'verified' ? 'status-verified' : s.status === 'pending' ? 'status-pending' : 'status-inactive'
                        }`}
                      >
                        {s.status}
                      </span>
                    </td>
                    <td>{s.count}</td>
                    <td>{formatMoney(s.total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : null}
    </AppShell>
  );
};

export default AuditorDashboard;
