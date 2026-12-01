import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatDateTime } from '@/lib/format';
import { useAuth } from '@/store/AuthContext';
import type { AdminUser, Role } from '@/types/api';

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';
const ROLES: Role[] = ['admin', 'officer', 'auditor', 'member'];
const STATUS_CLASS: Record<string, string> = { active: 'status-active', disabled: 'status-inactive' };

const UsersPage: React.FC = () => {
  const { user: me } = useAuth();
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  const [showForm, setShowForm] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<Role>('officer');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    apiClient
      .get<AdminUser[]>('/users')
      .then(({ data }) => setUsers(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setFieldErrors({});
    setError(null);
    try {
      await apiClient.post('/users', { email, password, role });
      setShowForm(false);
      setEmail('');
      setPassword('');
      setRole('officer');
      load();
    } catch (err: any) {
      if (err?.response?.data?.errors) setFieldErrors(err.response.data.errors);
      else setError(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const toggleStatus = async (u: AdminUser) => {
    setBusyId(u.id);
    setError(null);
    try {
      await apiClient.patch(`/users/${u.id}`, { status: u.status === 'active' ? 'disabled' : 'active' });
      load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  const changeRole = async (u: AdminUser, newRole: Role) => {
    setBusyId(u.id);
    setError(null);
    try {
      await apiClient.patch(`/users/${u.id}`, { role: newRole });
      load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <AppShell title="User Administration">
      <div className="mb-4 flex justify-end">
        <button
          type="button"
          onClick={() => setShowForm((v) => !v)}
          className="h-[42px] rounded-xl bg-[#F3E308] px-4 text-sm font-semibold text-[#142229] hover:opacity-90"
        >
          {showForm ? 'Cancel' : '+ New user'}
        </button>
      </div>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {showForm && (
        <form onSubmit={create} className="settings-card mb-6 p-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label className={labelClass}>Email *</label>
              <input className={inputClass} type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
              {fieldErrors.email && <p className="mt-1 text-xs text-red-400">{fieldErrors.email}</p>}
            </div>
            <div>
              <label className={labelClass}>Temporary password *</label>
              <input className={inputClass} type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
              {fieldErrors.password && <p className="mt-1 text-xs text-red-400">{fieldErrors.password}</p>}
            </div>
            <div>
              <label className={labelClass}>Role *</label>
              <select className={inputClass} value={role} onChange={(e) => setRole(e.target.value as Role)}>
                {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
          </div>
          <button type="submit" disabled={saving} className="mt-4 rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] disabled:opacity-50">
            {saving ? 'Creating…' : 'Create user'}
          </button>
        </form>
      )}

      <div className="chart-wrap">
        <table className="data-table">
          <thead><tr><th>Email</th><th>Role</th><th>Status</th><th>Last login</th><th></th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={5} className="text-center text-[#6C8494]">Loading…</td></tr>}
            {!loading && users.map((u) => (
              <tr key={u.id}>
                <td>{u.email}</td>
                <td>
                  <select
                    className="rounded-lg border border-[#243C47] bg-[#0D161A] px-2 py-1 text-xs text-white disabled:opacity-50"
                    value={u.roles[0] ?? 'member'}
                    disabled={u.id === me?.id || busyId === u.id}
                    onChange={(e) => changeRole(u, e.target.value as Role)}
                  >
                    {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
                  </select>
                </td>
                <td><span className={`status-pill ${STATUS_CLASS[u.status]}`}>{u.status}</span></td>
                <td className="text-[#6C8494]">{formatDateTime(u.last_login_at)}</td>
                <td>
                  <button
                    disabled={u.id === me?.id || busyId === u.id}
                    onClick={() => toggleStatus(u)}
                    className="rounded-lg border border-[#243C47] px-2.5 py-1 text-xs text-[#A0B4BE] hover:text-white disabled:opacity-40"
                  >
                    {u.status === 'active' ? 'Disable' : 'Activate'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
};

export default UsersPage;
