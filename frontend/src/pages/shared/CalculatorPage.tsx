import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import KpiCard from '@/components/KpiCard';
import { CURRENCY, formatMoney, formatDateTime } from '@/lib/format';
import { useAuth } from '@/store/AuthContext';
import type { Member, Paginated, ProjectionResponse, ProjectionHistoryItem } from '@/types/api';

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';

const OVERRIDE_FIELDS: Array<{ key: string; label: string; step?: string }> = [
  { key: 'monthly_employee', label: `Monthly employee contribution (${CURRENCY})`, step: '0.01' },
  { key: 'monthly_employer', label: `Monthly employer contribution (${CURRENCY})`, step: '0.01' },
  { key: 'years_to_retirement', label: 'Years to retirement' },
  { key: 'annual_return', label: 'Assumed annual return (e.g. 0.08)', step: '0.0001' },
  { key: 'payout_years', label: 'Payout years' },
  { key: 'annuity_rate', label: 'Annuity rate (e.g. 0.065)', step: '0.0001' },
];

// Used at /officer/calculator (can run for any member) and /member/calculator (self only).
interface Props {
  canChooseMember: boolean;
}

const CalculatorPage: React.FC<Props> = ({ canChooseMember }) => {
  const { user } = useAuth();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Member[]>([]);
  const [selected, setSelected] = useState<Member | null>(null);
  const [overrides, setOverrides] = useState<Record<string, string>>({});
  const [save, setSave] = useState(false);
  const [result, setResult] = useState<ProjectionResponse | null>(null);
  const [history, setHistory] = useState<ProjectionHistoryItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadHistory = (memberId?: number) => {
    apiClient
      .get<ProjectionHistoryItem[]>('/calculator/history', { params: memberId ? { member_id: memberId } : {} })
      .then(({ data }) => setHistory(data))
      .catch(() => setHistory([]));
  };

  useEffect(() => {
    if (!canChooseMember) loadHistory();
  }, [canChooseMember]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!canChooseMember || query.trim().length < 2) { setResults([]); return; }
    const t = setTimeout(() => {
      apiClient
        .get<Paginated<Member>>('/members', { params: { q: query.trim(), per_page: 6, status: 'active' } })
        .then(({ data }) => setResults(data.items))
        .catch(() => setResults([]));
    }, 300);
    return () => clearTimeout(t);
  }, [query, canChooseMember]);

  const run = async () => {
    if (canChooseMember && !selected) {
      setError('Choose a member first.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const payload: Record<string, unknown> = { ...overrides, save };
      if (selected) payload.member_id = selected.id;
      const { data } = await apiClient.post<ProjectionResponse>('/calculator/project', payload);
      setResult(data);
      if (save) loadHistory(selected?.id);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell title="Pension Calculator">
      <p className="mb-6 max-w-2xl text-sm text-[#A0B4BE]">
        This runs a simulation only — it never posts to the ledger. Figures default from the member's
        latest verified contributions and the current pension rules, and can be overridden below.
      </p>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      <div className="settings-card mb-6 p-6">
        {canChooseMember && (
          <div className="relative mb-4 max-w-md">
            <label className={labelClass}>Member *</label>
            {selected ? (
              <div className="flex items-center justify-between rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white">
                <span>{selected.full_name} ({selected.membership_number})</span>
                <button type="button" onClick={() => { setSelected(null); setHistory([]); }} className="text-xs text-[#6C8494] hover:text-white">change</button>
              </div>
            ) : (
              <>
                <input className={inputClass} placeholder="Search by name or membership no." value={query} onChange={(e) => setQuery(e.target.value)} />
                {results.length > 0 && (
                  <div className="absolute z-10 mt-1 w-full rounded-xl border border-[#243C47] bg-[#111D23] shadow-xl">
                    {results.map((m) => (
                      <button type="button" key={m.id} onClick={() => { setSelected(m); setResults([]); loadHistory(m.id); }}
                        className="block w-full px-3.5 py-2 text-left text-sm text-[#E8F2F6] hover:bg-[#1C2F38]">
                        {m.full_name} <span className="text-[#6C8494]">({m.membership_number})</span>
                      </button>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        )}
        {!canChooseMember && (
          <p className="mb-4 text-xs text-[#6C8494]">Running for your own account{user?.full_name ? ` (${user.full_name})` : ''}.</p>
        )}

        <p className="mb-2 text-xs font-medium text-[#A0B4BE]">Optional overrides (leave blank to use defaults)</p>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {OVERRIDE_FIELDS.map((f) => (
            <div key={f.key}>
              <label className={labelClass}>{f.label}</label>
              <input
                className={inputClass}
                type="number"
                step={f.step}
                value={overrides[f.key] ?? ''}
                onChange={(e) => setOverrides((o) => ({ ...o, [f.key]: e.target.value }))}
              />
            </div>
          ))}
        </div>

        <label className="mt-4 flex items-center gap-2 text-sm text-[#A0B4BE]">
          <input type="checkbox" checked={save} onChange={(e) => setSave(e.target.checked)} className="accent-[#F3E308]" />
          Save this projection to history
        </label>

        <button
          type="button"
          onClick={run}
          disabled={loading}
          className="mt-4 rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-50"
        >
          {loading ? 'Calculating…' : 'Run projection'}
        </button>
      </div>

      {result && (
        <>
          <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
            <KpiCard label="Projected balance at retirement" value={formatMoney(result.results.projected_balance)} tone="positive" />
            <KpiCard label="Estimated monthly benefit" value={formatMoney(result.results.estimated_monthly_benefit)} />
            <KpiCard label="Future contributions" value={formatMoney(result.results.total_future_contributions)} />
            <KpiCard label="Investment growth" value={formatMoney(result.results.investment_growth)} tone="positive" />
          </div>

          <div className="chart-wrap mb-6">
            <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Year-by-year schedule</p>
            <table className="data-table">
              <thead><tr><th>Year</th><th>Contributed (cumulative)</th><th>Growth (cumulative)</th><th>Balance</th></tr></thead>
              <tbody>
                {result.schedule.map((y) => (
                  <tr key={y.year}>
                    <td>{y.year}</td>
                    <td>{formatMoney(y.total_contributed)}</td>
                    <td>{formatMoney(y.growth)}</td>
                    <td>{formatMoney(y.balance)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="settings-card mb-6 p-6">
            <p className="mb-2 font-display text-sm font-semibold text-[#E8F2F6]">How this was calculated</p>
            <ul className="list-disc space-y-1 pl-5 text-sm text-[#A0B4BE]">
              {result.explanation.map((line, i) => <li key={i}>{line}</li>)}
            </ul>
            <p className="mt-3 text-xs italic text-amber-400">{result.disclaimer}</p>
          </div>
        </>
      )}

      {history.length > 0 && (
        <div className="chart-wrap">
          <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">Saved projection history</p>
          <table className="data-table">
            <thead><tr><th>Saved on</th><th>Years to retirement</th><th>Return assumed</th><th>Projected balance</th><th>Monthly benefit</th></tr></thead>
            <tbody>
              {history.map((h) => (
                <tr key={h.id}>
                  <td>{formatDateTime(h.created_at)}</td>
                  <td>{h.years_to_retirement}</td>
                  <td>{h.assumed_annual_return}</td>
                  <td>{formatMoney(h.projected_balance)}</td>
                  <td>{formatMoney(h.estimated_monthly_benefit)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </AppShell>
  );
};

export default CalculatorPage;
