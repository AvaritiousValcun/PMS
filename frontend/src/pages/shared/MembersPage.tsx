import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { CURRENCY } from '@/lib/format';
import type { Member, Paginated } from '@/types/api';

const STATUS_CLASS: Record<string, string> = {
  active: 'status-active',
  inactive: 'status-inactive',
  retired: 'status-inactive',
  deceased: 'status-urgent',
};

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';

const EMPTY_FORM = {
  first_name: '', last_name: '', dob: '', national_id: '', email: '', phone: '',
  monthly_salary: '', employment_start_date: '', job_title: '',
};

interface Props {
  canManage: boolean;
  basePath: string; // e.g. "/officer/members" or "/admin/members"
}

const MembersPage: React.FC<Props> = ({ canManage, basePath }) => {
  const navigate = useNavigate();
  const [data, setData] = useState<Paginated<Member> | null>(null);
  const [q, setQ] = useState('');
  const [status, setStatus] = useState('');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    const params: Record<string, string | number> = { page, per_page: 15 };
    if (q.trim()) params.q = q.trim();
    if (status) params.status = status;
    apiClient
      .get<Paginated<Member>>('/members', { params })
      .then(({ data }) => setData(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(load, [page, status]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    load();
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setFieldErrors({});
    setError(null);
    try {
      const payload: Record<string, unknown> = { ...form };
      Object.keys(payload).forEach((k) => {
        if (payload[k] === '') delete payload[k];
      });
      await apiClient.post('/members', payload);
      setShowForm(false);
      setForm(EMPTY_FORM);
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
    <AppShell title="Members">
      <form onSubmit={handleSearch} className="mb-4 flex flex-wrap items-end gap-3">
        <div className="min-w-[220px] flex-1">
          <label className={labelClass}>Search</label>
          <input className={inputClass} placeholder="Name, membership no. or national ID" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <div>
          <label className={labelClass}>Status</label>
          <select className={inputClass} value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}>
            <option value="">All</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
            <option value="retired">Retired</option>
            <option value="deceased">Deceased</option>
          </select>
        </div>
        <button type="submit" className="h-[42px] rounded-xl border border-[#243C47] px-4 text-sm text-[#E8F2F6] hover:border-[#F3E308]/50">
          Search
        </button>
        {canManage && (
          <button
            type="button"
            onClick={() => setShowForm((v) => !v)}
            className="h-[42px] rounded-xl bg-[#F3E308] px-4 text-sm font-semibold text-[#142229] hover:opacity-90"
          >
            {showForm ? 'Cancel' : '+ Register member'}
          </button>
        )}
      </form>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {showForm && canManage && (
        <form onSubmit={handleRegister} className="settings-card mb-6 grid grid-cols-1 gap-4 p-6 sm:grid-cols-2 lg:grid-cols-3">
          {([
            ['first_name', 'First name', 'text', true], ['last_name', 'Last name', 'text', true],
            ['dob', 'Date of birth', 'date', true], ['national_id', 'National ID', 'text', true],
            ['email', 'Email', 'email', false], ['phone', 'Phone', 'text', false],
            ['monthly_salary', `Monthly salary (${CURRENCY})`, 'number', false],
            ['employment_start_date', 'Employment start date', 'date', false],
            ['job_title', 'Job title', 'text', false],
          ] as const).map(([key, label, type, required]) => (
            <div key={key}>
              <label className={labelClass}>{label}{required && ' *'}</label>
              <input
                className={inputClass}
                type={type}
                required={required}
                value={(form as any)[key]}
                onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
              />
              {fieldErrors[key] && <p className="mt-1 text-xs text-red-400">{fieldErrors[key]}</p>}
            </div>
          ))}
          <div className="sm:col-span-2 lg:col-span-3">
            <button type="submit" disabled={saving} className="rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] disabled:opacity-50">
              {saving ? 'Registering…' : 'Register member'}
            </button>
          </div>
        </form>
      )}

      <div className="chart-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Membership No.</th><th>Name</th><th>Employer</th><th>Status</th><th>Registered</th>
            </tr>
          </thead>
          <tbody>
            {loading && (
              <tr><td colSpan={5} className="text-center text-[#6C8494]">Loading…</td></tr>
            )}
            {!loading && data?.items.length === 0 && (
              <tr><td colSpan={5} className="text-center text-[#6C8494]">No members match these filters.</td></tr>
            )}
            {!loading && data?.items.map((m) => (
              <tr key={m.id} className="cursor-pointer" onClick={() => navigate(`${basePath}/${m.id}`)}>
                <td>{m.membership_number}</td>
                <td>{m.full_name}</td>
                <td>{m.employer_name ?? '—'}</td>
                <td><span className={`status-pill ${STATUS_CLASS[m.status] ?? 'status-inactive'}`}>{m.status}</span></td>
                <td>{m.registered_on}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {data && data.pages > 1 && (
          <div className="mt-4 flex items-center justify-between text-xs text-[#6C8494]">
            <span>Page {data.page} of {data.pages} — {data.total} member(s)</span>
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

export default MembersPage;
