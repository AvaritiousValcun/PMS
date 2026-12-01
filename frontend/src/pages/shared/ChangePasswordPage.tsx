import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiClient, extractErrorMessage } from '@/api/client';
import { useAuth } from '@/store/AuthContext';
import AppShell from '@/layouts/AppShell';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';

// Mirrors backend validate_password: 10+ chars with upper, lower and a digit.
function passwordProblem(pw: string): string | null {
  if (pw.length < 10) return 'Use at least 10 characters.';
  if (!/[a-z]/.test(pw) || !/[A-Z]/.test(pw) || !/\d/.test(pw)) return 'Include upper-case, lower-case and a digit.';
  return null;
}

const ChangePasswordPage: React.FC = () => {
  const { user, primaryRole, passwordChanged } = useAuth();
  const navigate = useNavigate();
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const [busy, setBusy] = useState(false);
  const forced = !!user?.must_change_password;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const problem = passwordProblem(next);
    if (problem) return setError(problem);
    if (next !== confirm) return setError('The two new passwords do not match.');
    setBusy(true);
    try {
      await apiClient.post('/auth/change-password', { current_password: current, new_password: next });
      passwordChanged();
      setDone(true);
      setCurrent(''); setNext(''); setConfirm('');
      if (forced) navigate(`/${primaryRole ?? ''}`, { replace: true });
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppShell title="Change password">
      <div className="mx-auto max-w-md rounded-2xl border border-[#1C2F38] bg-[#111D23] p-6">
        <h1 className="text-xl font-semibold text-white">Change password</h1>
        <p className="mt-1 text-sm text-[#A0B4BE]">
          {forced ? 'An administrator set your password. Choose your own before continuing.' : 'Pick a new password for your account.'}
        </p>
        {error && <p role="alert" className="mt-4 rounded-lg border border-red-800 bg-red-950/40 p-3 text-sm text-red-300">{error}</p>}
        {done && !forced && <p role="status" className="mt-4 rounded-lg border border-emerald-800 bg-emerald-950/40 p-3 text-sm text-emerald-300">Password updated.</p>}
        <form onSubmit={submit} className="mt-5 space-y-4">
          <div><Label htmlFor="cur">Current password</Label>
            <Input id="cur" type="password" autoComplete="current-password" value={current} onChange={(e) => setCurrent(e.target.value)} required /></div>
          <div><Label htmlFor="new">New password</Label>
            <Input id="new" type="password" autoComplete="new-password" value={next} onChange={(e) => setNext(e.target.value)} required /></div>
          <div><Label htmlFor="conf">Confirm new password</Label>
            <Input id="conf" type="password" autoComplete="new-password" value={confirm} onChange={(e) => setConfirm(e.target.value)} required /></div>
          <Button type="submit" disabled={busy} className="w-full">{busy ? 'Saving…' : 'Update password'}</Button>
        </form>
      </div>
    </AppShell>
  );
};

export default ChangePasswordPage;
