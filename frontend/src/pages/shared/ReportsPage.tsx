import React, { useEffect, useState } from 'react';
import SlidingTabs from '@/components/motion/SlidingTabs';
import { apiClient, extractErrorMessage, getStoredToken } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import type { ReportResponse } from '@/types/api';

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';

const STAFF_TYPES: Array<{ value: string; label: string }> = [
  { value: 'members', label: 'Members' },
  { value: 'contributions', label: 'Contributions' },
  { value: 'employer-contributions', label: 'Employer contributions' },
  { value: 'monthly-summary', label: 'Monthly summary' },
];
const PERSONAL_TYPES: Array<{ value: string; label: string }> = [
  { value: 'statement', label: 'My statement' },
  { value: 'projection', label: 'My retirement projection' },
];

interface Props {
  // Which report types this role may generate. Members only get the personal ones (reports:self:read).
  scope: 'staff' | 'personal' | 'both';
}

const ReportsPage: React.FC<Props> = ({ scope }) => {
  const types = scope === 'personal' ? PERSONAL_TYPES : scope === 'staff' ? STAFF_TYPES : [...STAFF_TYPES, ...PERSONAL_TYPES];
  const [rtype, setRtype] = useState(types[0].value);
  const [filters, setFilters] = useState<Record<string, string>>({});
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => { setReport(null); setError(null); }, [rtype]);

  const run = () => {
    setLoading(true);
    setError(null);
    const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
    apiClient
      .get<ReportResponse>(`/reports/${rtype}`, { params: { ...params, format: 'json' } })
      .then(({ data }) => setReport(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  const download = (format: 'pdf' | 'xlsx') => {
    const params = new URLSearchParams(Object.fromEntries(Object.entries(filters).filter(([, v]) => v)));
    params.set('format', format);
    const base = (import.meta.env.VITE_API_BASE_URL as string | undefined) || '/api/v1';
    const token = getStoredToken();
    fetch(`${base}/reports/${rtype}?${params.toString()}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((res) => {
        if (!res.ok) throw new Error('Download failed');
        return res.blob();
      })
      .then((blob) => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${rtype}.${format}`;
        a.click();
        window.URL.revokeObjectURL(url);
      })
      .catch(() => setError(`Could not download the ${format.toUpperCase()} file.`));
  };

  return (
    <AppShell title="Reports">
      <div className="settings-card mb-6 p-6">
        <SlidingTabs
          className="mb-4"
          ariaLabel="Report type"
          idPrefix="report"
          tabs={types.map((t) => ({ value: t.value, label: t.label }))}
          value={rtype}
          onChange={(v) => setRtype(v as typeof rtype)}
        />

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div><label className={labelClass}>From</label><input type="date" className={inputClass} value={filters.from ?? ''} onChange={(e) => setFilters((f) => ({ ...f, from: e.target.value }))} /></div>
          <div><label className={labelClass}>To</label><input type="date" className={inputClass} value={filters.to ?? ''} onChange={(e) => setFilters((f) => ({ ...f, to: e.target.value }))} /></div>
          {(rtype === 'contributions' || rtype === 'monthly-summary') && (
            <>
              <div><label className={labelClass}>Year</label><input type="number" className={inputClass} value={filters.year ?? ''} onChange={(e) => setFilters((f) => ({ ...f, year: e.target.value }))} /></div>
              <div><label className={labelClass}>Month</label><input type="number" min={1} max={12} className={inputClass} value={filters.month ?? ''} onChange={(e) => setFilters((f) => ({ ...f, month: e.target.value }))} /></div>
            </>
          )}
        </div>

        <div className="mt-4 flex flex-wrap gap-3">
          <button type="button" onClick={run} disabled={loading} className="rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-50">
            {loading ? 'Generating…' : 'Generate'}
          </button>
          <button type="button" onClick={() => download('pdf')} className="rounded-xl border border-[#243C47] px-4 py-2.5 text-sm text-[#A0B4BE] hover:text-white">Download PDF</button>
          <button type="button" onClick={() => download('xlsx')} className="rounded-xl border border-[#243C47] px-4 py-2.5 text-sm text-[#A0B4BE] hover:text-white">Download Excel</button>
        </div>
      </div>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {report && (
        <div className="chart-wrap">
          <p className="font-display text-base font-semibold text-[#E8F2F6]">{report.title}</p>
          {report.subtitle && <p className="mb-3 text-xs text-[#6C8494]">{report.subtitle}</p>}
          <table className="data-table">
            <thead><tr>{report.columns.map((c) => <th key={c.key}>{c.label}</th>)}</tr></thead>
            <tbody>
              {report.rows.length === 0 && (
                <tr><td colSpan={report.columns.length} className="text-center text-[#6C8494]">No rows for these filters.</td></tr>
              )}
              {report.rows.map((row, i) => (
                <tr key={i}>
                  {report.columns.map((c) => <td key={c.key}>{String(row[c.key] ?? '—')}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
          {report.notes && report.notes.length > 0 && (
            <ul className="mt-3 list-disc space-y-1 pl-5 text-xs text-[#6C8494]">
              {report.notes.map((n, i) => <li key={i}>{n}</li>)}
            </ul>
          )}
        </div>
      )}
    </AppShell>
  );
};

export default ReportsPage;
