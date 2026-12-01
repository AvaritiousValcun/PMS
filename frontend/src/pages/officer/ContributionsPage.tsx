import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatMoney } from '@/lib/format';
import type { Contribution, Paginated, Member } from '@/types/api';

const STATUS_CLASS: Record<string, string> = { verified: 'status-verified', pending: 'status-pending', rejected: 'status-urgent' };
const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';
const today = new Date();

const ContributionsPage: React.FC = () => {
  const [data, setData] = useState<Paginated<Contribution> | null>(null);
  const [status, setStatus] = useState('');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  const [showForm, setShowForm] = useState(false);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Member[]>([]);
  const [selected, setSelected] = useState<Member | null>(null);
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [employee, setEmployee] = useState('');
  const [employer, setEmployer] = useState('');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    const params: Record<string, string | number> = { page, per_page: 15 };
    if (status) params.status = status;
    apiClient
      .get<Paginated<Contribution>>('/contributions', { params })
      .then(({ data }) => setData(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(load, [page, status]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (query.trim().length < 2) { setResults([]); return; }
    const t = setTimeout(() => {
      apiClient.get<Paginated<Member>>('/members', { params: { q: query.trim(), per_page: 6, status: 'active' } })
        .then(({ data }) => setResults(data.items)).catch(() => setResults([]));
    }, 300);
    return () => clearTimeout(t);
  }, [query]);

  const act = async (id: number, action: 'verify' | 'reject') => {
    let reason: string | null = null;
    if (action === 'reject') {
      reason = window.prompt('Reason for rejecting this contribution:');
      if (!reason) return;
    }
    setBusyId(id);
    setError(null);
    try {
      await apiClient.post(`/contributions/${id}/${action}`, action === 'reject' ? { reason } : {});
      load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  const handleRecord = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected) return;
    setSaving(true);
    setFieldErrors({});
    setError(null);
    try {
      const payload: Record<string, unknown> = { member_id: selected.id, year, month };
      if (employee) payload.employee_amount = employee;
      if (employer) payload.employer_amount = employer;
      await apiClient.post('/contributions', payload);
      setShowForm(false);
      setSelected(null);
      setQuery('');
      setEmployee('');
      setEmployer('');
      setStatus('');
      setPage(1);
      load();
    } catch (err: any) {
      if (err?.response?.data?.errors) setFieldErrors(err.response.data.errors);
      else setError(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppShell title="Contributions">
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
        <button
          type="button"
          onClick={() => setShowForm((v) => !v)}
          className="h-[42px] rounded-xl bg-[#F3E308] px-4 text-sm font-semibold text-[#142229] hover:opacity-90"
        >
          {showForm ? 'Cancel' : '+ Record contribution'}
        </button>
      </div>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {showForm && (
        <form onSubmit={handleRecord} className="settings-card mb-6 p-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="relative sm:col-span-2">
              <label className={labelClass}>Member *</label>
              {selected ? (
                <div className="flex items-center justify-between rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white">
                  <span>{selected.full_name} ({selected.membership_number})</span>
                  <button type="button" onClick={() => setSelected(null)} className="text-xs text-[#6C8494] hover:text-white">change</button>
                </div>
              ) : (
                <>
                  <input className={inputClass} placeholder="Search by name or membership no." value={query} onChange={(e) => setQuery(e.target.value)} />
                  {results.length > 0 && (
                    <div className="absolute z-10 mt-1 w-full rounded-xl border border-[#243C47] bg-[#111D23] shadow-xl">
                      {results.map((m) => (
                        <button type="button" key={m.id} onClick={() => { setSelected(m); setResults([]); }}
                          className="block w-full px-3.5 py-2 text-left text-sm text-[#E8F2F6] hover:bg-[#1C2F38]">
                          {m.full_name} <span className="text-[#6C8494]">({m.membership_number})</span>
                        </button>
                      ))}
                    </div>
                  )}
                </>
              )}
              {fieldErrors.member_id && <p className="mt-1 text-xs text-red-400">{fieldErrors.member_id}</p>}
            </div>
            <div>
              <label className={labelClass}>Year</label>
              <input className={inputClass} type="number" value={year} onChange={(e) => setYear(Number(e.target.value))} />
            </div>
            <div>
              <label className={labelClass}>Month</label>
              <input className={inputClass} type="number" min={1} max={12} value={month} onChange={(e) => setMonth(Number(e.target.value))} />
            </div>
            <div>
              <label className={labelClass}>Employee amount (optional)</label>
              <input className={inputClass} type="number" step="0.01" placeholder="Defaults from salary × rules" value={employee} onChange={(e) => setEmployee(e.target.value)} />
            </div>
            <div>
              <label className={labelClass}>Employer amount (optional)</label>
              <input className={inputClass} type="number" step="0.01" placeholder="Defaults from salary × rules" value={employer} onChange={(e) => setEmployer(e.target.value)} />
            </div>
          </div>
          {fieldErrors.period && <p className="mt-2 text-xs text-red-400">{fieldErrors.period}</p>}
          {fieldErrors.amount && <p className="mt-2 text-xs text-red-400">{fieldErrors.amount}</p>}
          <button type="submit" disabled={saving || !selected} className="mt-4 rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] disabled:opacity-50">
            {saving ? 'Recording…' : 'Record contribution'}
          </button>
        </form>
      )}

      <div className="chart-wrap">
        <table className="data-table">
          <thead>
            <tr><th>Reference</th><th>Member</th><th>Period</th><th>Employee</th><th>Employer</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            {loading && <tr><td colSpan={7} className="text-center text-[#6C8494]">Loading…</td></tr>}
            {!loading && data?.items.length === 0 && (
              <tr><td colSpan={7} className="text-center text-[#6C8494]">No contributions match these filters.</td></tr>
            )}
            {!loading && data?.items.map((c) => (
              <tr key={c.id}>
                <td className="text-[#6C8494]">{c.reference_code}</td>
                <td>{c.member_name} <span className="text-[#6C8494]">({c.membership_number})</span></td>
                <td>{c.period_start.slice(0, 7)}</td>
                <td>{formatMoney(c.employee_amount)}</td>
                <td>{formatMoney(c.employer_amount)}</td>
                <td><span className={`status-pill ${STATUS_CLASS[c.status]}`}>{c.status}</span></td>
                <td>
                  {c.status === 'pending' && (
                    <div className="flex gap-2">
                      <button disabled={busyId === c.id} onClick={() => act(c.id, 'verify')}
                        className="rounded-lg border border-emerald-700/50 px-2.5 py-1 text-xs text-emerald-400 hover:bg-emerald-900/20 disabled:opacity-40">
                        Verify
                      </button>
                      <button disabled={busyId === c.id} onClick={() => act(c.id, 'reject')}
                        className="rounded-lg border border-red-700/50 px-2.5 py-1 text-xs text-red-400 hover:bg-red-900/20 disabled:opacity-40">
                        Reject
                      </button>
                    </div>
                  )}
                  {c.status === 'rejected' && c.rejection_reason && (
                    <span className="text-xs text-[#6C8494]" title={c.rejection_reason}>reason: {c.rejection_reason}</span>
                  )}
                </td>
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

export default ContributionsPage;
