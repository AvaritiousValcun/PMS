import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import type { Employer, Paginated } from '@/types/api';

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';
const EMPTY_FORM = { name: '', registration_number: '', contact_email: '', contact_phone: '', address: '' };
const STATUS_CLASS: Record<string, string> = { active: 'status-active', inactive: 'status-inactive' };

// Officer-only: the permission matrix never gives admin employers:read/write
// (see auth/permissions.py), so there is no /admin/employers route.
const EmployersPage: React.FC = () => {
  const [data, setData] = useState<Paginated<Employer> | null>(null);
  const [q, setQ] = useState('');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState(false);

  const [editingId, setEditingId] = useState<number | null>(null);
  const [editForm, setEditForm] = useState(EMPTY_FORM);
  const [busyId, setBusyId] = useState<number | null>(null);

  const load = () => {
    setLoading(true);
    const params: Record<string, string | number> = { page, per_page: 15 };
    if (q.trim()) params.q = q.trim();
    apiClient
      .get<Paginated<Employer>>('/employers', { params })
      .then(({ data }) => setData(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(load, [page]); // eslint-disable-line react-hooks/exhaustive-deps

  const search = (e: React.FormEvent) => { e.preventDefault(); setPage(1); load(); };

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setFieldErrors({});
    setError(null);
    try {
      const payload: Record<string, unknown> = { ...form };
      Object.keys(payload).forEach((k) => { if (payload[k] === '') delete payload[k]; });
      await apiClient.post('/employers', payload);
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

  const startEdit = (emp: Employer) => {
    setEditingId(emp.id);
    setEditForm({
      name: emp.name, registration_number: emp.registration_number ?? '',
      contact_email: emp.contact_email ?? '', contact_phone: emp.contact_phone ?? '',
      address: emp.address ?? '',
    });
  };

  const saveEdit = async (id: number) => {
    setBusyId(id);
    setError(null);
    try {
      await apiClient.patch(`/employers/${id}`, editForm);
      setEditingId(null);
      load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  const toggleStatus = async (emp: Employer) => {
    setBusyId(emp.id);
    setError(null);
    try {
      await apiClient.patch(`/employers/${emp.id}`, { status: emp.status === 'active' ? 'inactive' : 'active' });
      load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <AppShell title="Employers">
      <form onSubmit={search} className="mb-4 flex flex-wrap items-end gap-3">
        <div className="min-w-[220px] flex-1">
          <label className={labelClass}>Search</label>
          <input className={inputClass} placeholder="Employer name" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <button type="submit" className="h-[42px] rounded-xl border border-[#243C47] px-4 text-sm text-[#E8F2F6] hover:border-[#F3E308]/50">Search</button>
        <button type="button" onClick={() => setShowForm((v) => !v)} className="h-[42px] rounded-xl bg-[#F3E308] px-4 text-sm font-semibold text-[#142229] hover:opacity-90">
          {showForm ? 'Cancel' : '+ New employer'}
        </button>
      </form>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {showForm && (
        <form onSubmit={create} className="settings-card mb-6 grid grid-cols-1 gap-4 p-6 sm:grid-cols-2 lg:grid-cols-3">
          {([
            ['name', 'Employer name', true], ['registration_number', 'Registration number', false],
            ['contact_email', 'Contact email', false], ['contact_phone', 'Contact phone', false],
            ['address', 'Address', false],
          ] as const).map(([key, label, required]) => (
            <div key={key}>
              <label className={labelClass}>{label}{required && ' *'}</label>
              <input className={inputClass} required={required} value={(form as any)[key]} onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))} />
              {fieldErrors[key] && <p className="mt-1 text-xs text-red-400">{fieldErrors[key]}</p>}
            </div>
          ))}
          <div className="sm:col-span-2 lg:col-span-3">
            <button type="submit" disabled={saving} className="rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] disabled:opacity-50">
              {saving ? 'Creating…' : 'Create employer'}
            </button>
          </div>
        </form>
      )}

      <div className="chart-wrap">
        <table className="data-table">
          <thead><tr><th>Name</th><th>Registration No.</th><th>Contact</th><th>Members</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={6} className="text-center text-[#6C8494]">Loading…</td></tr>}
            {!loading && data?.items.length === 0 && (
              <tr><td colSpan={6} className="text-center text-[#6C8494]">No employers match these filters.</td></tr>
            )}
            {!loading && data?.items.map((emp) => (
              <React.Fragment key={emp.id}>
                {editingId === emp.id ? (
                  <tr>
                    <td colSpan={6}>
                      <div className="grid grid-cols-1 gap-3 py-2 sm:grid-cols-2 lg:grid-cols-5">
                        {(['name', 'registration_number', 'contact_email', 'contact_phone', 'address'] as const).map((key) => (
                          <input key={key} className={inputClass} placeholder={key.replace('_', ' ')} value={(editForm as any)[key]}
                            onChange={(e) => setEditForm((f) => ({ ...f, [key]: e.target.value }))} />
                        ))}
                      </div>
                      <div className="flex gap-2 pb-2">
                        <button onClick={() => saveEdit(emp.id)} disabled={busyId === emp.id} className="rounded-lg bg-[#F3E308] px-3 py-1.5 text-xs font-semibold text-[#142229] disabled:opacity-50">Save</button>
                        <button onClick={() => setEditingId(null)} className="rounded-lg border border-[#243C47] px-3 py-1.5 text-xs text-[#A0B4BE]">Cancel</button>
                      </div>
                    </td>
                  </tr>
                ) : (
                  <tr>
                    <td>{emp.name}</td>
                    <td className="text-[#6C8494]">{emp.registration_number ?? '—'}</td>
                    <td className="text-[#6C8494]">{emp.contact_email ?? emp.contact_phone ?? '—'}</td>
                    <td>{emp.member_count}</td>
                    <td><span className={`status-pill ${STATUS_CLASS[emp.status]}`}>{emp.status}</span></td>
                    <td className="flex gap-2">
                      <button onClick={() => startEdit(emp)} className="rounded-lg border border-[#243C47] px-2.5 py-1 text-xs text-[#A0B4BE] hover:text-white">Edit</button>
                      <button onClick={() => toggleStatus(emp)} disabled={busyId === emp.id} className="rounded-lg border border-[#243C47] px-2.5 py-1 text-xs text-[#A0B4BE] hover:text-white disabled:opacity-40">
                        {emp.status === 'active' ? 'Deactivate' : 'Activate'}
                      </button>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            ))}
          </tbody>
        </table>
        {data && data.pages > 1 && (
          <div className="mt-4 flex items-center justify-between text-xs text-[#6C8494]">
            <span>Page {data.page} of {data.pages} — {data.total} employer(s)</span>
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

export default EmployersPage;
