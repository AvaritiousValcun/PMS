import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { useAuth } from '@/store/AuthContext';
import type { BeneficiaryList } from '@/types/api';

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';
const EMPTY = { full_name: '', relationship: '', dob: '', phone: '', share_percent: '' };

const BeneficiariesPage: React.FC = () => {
  const { user } = useAuth();
  const memberId = user?.member_id;
  const [data, setData] = useState<BeneficiaryList | null>(null);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const base = `/benefits/members/${memberId}/beneficiaries`;

  const load = () =>
    apiClient
      .get<BeneficiaryList>(base)
      .then(({ data: d }) => setData(d))
      .catch((err) => setError(extractErrorMessage(err)));

  useEffect(() => {
    if (memberId) load();
  }, [memberId]); // eslint-disable-line react-hooks/exhaustive-deps

  const add = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await apiClient.post(base, { ...form, dob: form.dob || undefined, phone: form.phone || undefined });
      setForm(EMPTY);
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const remove = async (id: number) => {
    setError(null);
    try {
      await apiClient.delete(`${base}/${id}`);
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const total = Number(data?.total_percent ?? 0);

  return (
    <AppShell title="Beneficiaries">
      <p className="mb-6 max-w-2xl text-sm text-[#A0B4BE]">
        Nominate who receives your balance if you pass away. Shares must total exactly 100% for a
        death benefit to be paid. Every change is recorded in the audit log.
      </p>
      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      <div className="settings-card mb-6 p-6">
        <div className="mb-3 flex items-center justify-between">
          <p className="font-display text-sm font-semibold text-[#E8F2F6]">Your nominees</p>
          <span className={`status-pill ${data?.complete ? 'status-verified' : 'status-pending'}`}>
            {total}% allocated
          </span>
        </div>
        {data && data.items.length === 0 && <p className="text-sm text-[#6C8494]">No beneficiaries yet.</p>}
        {data && data.items.length > 0 && (
          <table className="data-table">
            <thead>
              <tr><th>Name</th><th>Relationship</th><th>Share</th><th /></tr>
            </thead>
            <tbody>
              {data.items.map((b) => (
                <tr key={b.id}>
                  <td>{b.full_name}</td>
                  <td>{b.relationship}</td>
                  <td>{b.share_percent}%</td>
                  <td className="text-right">
                    <button type="button" onClick={() => remove(b.id)} className="text-xs text-red-300 hover:underline">
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {total < 100 && (
        <form onSubmit={add} className="settings-card grid grid-cols-1 gap-4 p-6 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <label className={labelClass}>Full name</label>
            <input className={inputClass} required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          </div>
          <div>
            <label className={labelClass}>Relationship</label>
            <input className={inputClass} required value={form.relationship} onChange={(e) => setForm({ ...form, relationship: e.target.value })} />
          </div>
          <div>
            <label className={labelClass}>Share (%) — up to {100 - total}</label>
            <input className={inputClass} required inputMode="decimal" value={form.share_percent} onChange={(e) => setForm({ ...form, share_percent: e.target.value })} />
          </div>
          <div>
            <label className={labelClass}>Date of birth (optional)</label>
            <input className={inputClass} type="date" value={form.dob} onChange={(e) => setForm({ ...form, dob: e.target.value })} />
          </div>
          <div>
            <label className={labelClass}>Phone (optional)</label>
            <input className={inputClass} value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          </div>
          <div className="flex items-end">
            <button type="submit" disabled={saving} className="rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-40">
              {saving ? 'Adding…' : 'Add beneficiary'}
            </button>
          </div>
        </form>
      )}
    </AppShell>
  );
};

export default BeneficiariesPage;
