import React, { useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatMoney } from '@/lib/format';
import type { InterestRun } from '@/types/api';

const inputClass =
  'rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';

// Defaults to the last completed month; the backend refuses a month that has not ended.
function lastMonth() {
  const d = new Date();
  d.setDate(1);
  d.setMonth(d.getMonth() - 1);
  return { year: d.getFullYear(), month: d.getMonth() + 1 };
}

const InterestPage: React.FC = () => {
  const [{ year, month }, setPeriod] = useState(lastMonth);
  const [result, setResult] = useState<InterestRun | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const run = async (dry_run: boolean) => {
    if (!dry_run && !window.confirm(`Credit interest for ${year}-${String(month).padStart(2, '0')} to all active accounts?`)) return;
    setBusy(true);
    setError(null);
    try {
      const { data } = await apiClient.post<InterestRun>('/interest/credit', { year, month, dry_run });
      setResult(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppShell title="Interest Crediting">
      <p className="mb-6 max-w-2xl text-sm text-[#A0B4BE]">
        Credits one month of interest to every active account, calculated on the balance at the start
        of that month at the annual rate set under Rules. Preview first; running a month twice never
        pays twice.
      </p>
      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}
      <div className="settings-card flex flex-wrap items-end gap-3 p-6">
        <input className={`${inputClass} w-28`} type="number" min={2000} max={2100} value={year}
               onChange={(e) => setPeriod({ year: Number(e.target.value), month })} />
        <select className={inputClass} value={month} onChange={(e) => setPeriod({ year, month: Number(e.target.value) })}>
          {Array.from({ length: 12 }, (_, i) => (
            <option key={i + 1} value={i + 1}>{new Date(2000, i, 1).toLocaleString('en', { month: 'long' })}</option>
          ))}
        </select>
        <button type="button" disabled={busy} onClick={() => run(true)} className="rounded-xl border border-[#243C47] px-5 py-2.5 text-sm text-[#E8F2F6] hover:border-[#F3E308] disabled:opacity-40">Preview</button>
        <button type="button" disabled={busy} onClick={() => run(false)} className="rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-40">Credit interest</button>
      </div>
      {result && (
        <div className="settings-card mt-6 p-6 text-sm text-[#E8F2F6]">
          <p className="font-display font-semibold">{result.dry_run ? 'Preview' : 'Credited'} for {result.period}</p>
          <p className="mt-2 text-[#A0B4BE]">
            {result.accounts} account(s) · {formatMoney(result.total)} at {(Number(result.rate) * 100).toFixed(2)}% a year
            {result.already_credited > 0 && <> · {result.already_credited} already credited earlier</>}
          </p>
        </div>
      )}
    </AppShell>
  );
};

export default InterestPage;
