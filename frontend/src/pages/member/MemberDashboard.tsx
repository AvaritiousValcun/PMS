import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import KpiCard from '@/components/KpiCard';
import TrendChart from '@/components/TrendChart';
import { formatMoney, formatDateTime } from '@/lib/format';
import type { MemberDashboard as MemberDashboardData } from '@/types/api';

const MemberDashboard: React.FC = () => {
  const [data, setData] = useState<MemberDashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiClient
      .get<MemberDashboardData>('/dashboard')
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
          ● {data ? `Membership ${data.profile.membership_number} · ${data.profile.status}` : '…'}
        </span>
        <h2 className="mt-4 font-display text-3xl font-semibold leading-tight text-white sm:text-4xl">
          {data ? `Welcome back, ${data.profile.full_name.split(' ')[0]}.` : 'Welcome back.'}
        </h2>
        <p className="mt-3 max-w-2xl text-sm text-[#A0B4BE]">
          Your pension account, contributions and retirement outlook, in one place.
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
            <KpiCard label="Account balance" value={formatMoney(data.balance)} tone="positive" />
            <KpiCard label="Your contributions" value={formatMoney(data.employee_total)} />
            <KpiCard label="Employer contributions" value={formatMoney(data.employer_total)} />
            <KpiCard label="Pending records" value={String(data.pending_count)} tone={data.pending_count > 0 ? 'warning' : 'default'} />
          </div>

          <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <TrendChart data={data.contribution_history} title="Contribution history — last 12 months" />
            </div>
            <div className="chart-wrap">
              <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Retirement outlook</p>
              {data.retirement_estimate ? (
                <div className="space-y-2 text-sm">
                  <p className="text-[#A0B4BE]">
                    Projected balance in {data.retirement_estimate.years_to_retirement} years
                  </p>
                  <p className="financial-value !text-xl">{formatMoney(data.retirement_estimate.projected_balance)}</p>
                  <p className="text-[#A0B4BE]">Estimated monthly benefit</p>
                  <p className="font-semibold text-[#E8F2F6]">{formatMoney(data.retirement_estimate.estimated_monthly_benefit)}</p>
                  <p className="mt-3 text-[11px] leading-relaxed text-[#6C8494]">{data.retirement_estimate.disclaimer}</p>
                </div>
              ) : (
                <p className="text-xs text-[#6C8494]">
                  Not enough information to run a projection yet. Visit the calculator to set your assumptions.
                </p>
              )}
            </div>
          </div>

          <div className="mt-6 chart-wrap">
            <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Recent activity</p>
            <table className="data-table">
              <thead>
                <tr>
                  <th>When</th>
                  <th>Type</th>
                  <th>Source</th>
                  <th>Amount</th>
                </tr>
              </thead>
              <tbody>
                {data.recent_activity.map((t: any) => (
                  <tr key={t.id}>
                    <td>{formatDateTime(t.posted_at)}</td>
                    <td className="capitalize">{t.type}</td>
                    <td className="capitalize">{t.source}</td>
                    <td>{formatMoney(t.amount)}</td>
                  </tr>
                ))}
                {data.recent_activity.length === 0 && (
                  <tr>
                    <td colSpan={4} className="text-center text-[#6C8494]">
                      No activity yet.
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

export default MemberDashboard;
