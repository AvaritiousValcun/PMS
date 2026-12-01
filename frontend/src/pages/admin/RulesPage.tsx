import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatDateTime } from '@/lib/format';
import type { PensionRule } from '@/types/api';

const LABELS: Record<string, string> = {
  employee_contribution_rate: 'Employee contribution rate (of salary)',
  employer_contribution_rate: 'Employer contribution rate (of salary)',
  normal_retirement_age: 'Normal retirement age',
  default_annual_return: 'Default assumed annual return',
  default_payout_years: 'Default payout years',
  annuity_rate: 'Annuity rate',
  annual_interest_rate: 'Annual interest credited to balances',
};

const RulesPage: React.FC = () => {
  const [rules, setRules] = useState<PensionRule[]>([]);
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    apiClient
      .get<PensionRule[]>('/rules')
      .then(({ data }) => {
        setRules(data);
        setDrafts(Object.fromEntries(data.map((r) => [r.key, r.value])));
      })
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const save = async (key: string) => {
    setSaving(key);
    setError(null);
    try {
      const { data } = await apiClient.patch<PensionRule>(`/rules/${key}`, { value: drafts[key] });
      setRules((rs) => rs.map((r) => (r.key === key ? data : r)));
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSaving(null);
    }
  };

  return (
    <AppShell title="Pension Rules">
      <p className="mb-6 max-w-2xl text-sm text-[#A0B4BE]">
        These configurable rules drive contribution defaults and calculator projections across the
        system. Changes are audited and apply immediately to new calculations.
      </p>
      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}
      {loading && <p className="text-sm text-[#6C8494]">Loading…</p>}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {rules.map((r) => (
          <div key={r.key} className="settings-card p-6">
            <p className="font-display text-sm font-semibold text-[#E8F2F6]">{LABELS[r.key] ?? r.key}</p>
            <p className="mt-1 text-xs text-[#6C8494]">
              Allowed range: {r.min} – {r.max}
              {r.updated_at && <> · last changed {formatDateTime(r.updated_at)}</>}
            </p>
            <div className="mt-3 flex items-center gap-3">
              <input
                className="w-40 rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]"
                value={drafts[r.key] ?? ''}
                onChange={(e) => setDrafts((d) => ({ ...d, [r.key]: e.target.value }))}
              />
              <button
                type="button"
                onClick={() => save(r.key)}
                disabled={saving === r.key || drafts[r.key] === r.value}
                className="rounded-xl bg-[#F3E308] px-4 py-2.5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-40"
              >
                {saving === r.key ? 'Saving…' : 'Save'}
              </button>
            </div>
          </div>
        ))}
      </div>
    </AppShell>
  );
};

export default RulesPage;
