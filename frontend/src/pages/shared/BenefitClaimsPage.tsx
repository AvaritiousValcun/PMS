import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatDateTime, formatMoney } from '@/lib/format';
import type { BenefitClaim, Member, Paginated } from '@/types/api';

type Mode = 'officer' | 'admin' | 'auditor';
const STATUS_CLASS = { pending: 'status-pending', approved: 'status-verified', rejected: 'status-urgent' } as const;
const inputClass =
  'rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';

// officer: request claims. admin: approve/reject them (a different person from the requester).
// auditor: read-only. Enforced by the backend permission matrix; this only picks what to show.
const BenefitClaimsPage: React.FC<{ mode: Mode }> = ({ mode }) => {
  const [claims, setClaims] = useState<BenefitClaim[]>([]);
  const [members, setMembers] = useState<Member[]>([]);
  const [memberId, setMemberId] = useState('');
  const [claimType, setClaimType] = useState('retirement');
  const [busy, setBusy] = useState<number | 'new' | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () =>
    apiClient
      .get<Paginated<BenefitClaim>>('/benefits/claims', { params: { per_page: 50 } })
      .then(({ data }) => setClaims(data.items))
      .catch((err) => setError(extractErrorMessage(err)));

  useEffect(() => {
    load();
    if (mode === 'officer') {
      apiClient
        .get<Paginated<Member>>('/members', { params: { per_page: 100, status: 'active' } })
        .then(({ data }) => setMembers(data.items))
        .catch((err) => setError(extractErrorMessage(err)));
    }
  }, [mode]);

  const request = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy('new');
    setError(null);
    try {
      await apiClient.post('/benefits/claims', { member_id: Number(memberId), claim_type: claimType });
      setMemberId('');
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusy(null);
    }
  };

  const decide = async (c: BenefitClaim, approve: boolean) => {
    const reason = approve ? undefined : window.prompt('Reason for rejecting this claim?')?.trim();
    if (!approve && !reason) return;
    if (approve && !window.confirm(`Pay out ${c.member_name}'s full balance and close the account? This cannot be undone.`)) return;
    setBusy(c.id);
    setError(null);
    try {
      await apiClient.post(`/benefits/claims/${c.id}/${approve ? 'approve' : 'reject'}`, approve ? {} : { reason });
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setBusy(null);
    }
  };

  return (
    <AppShell title="Benefit Claims">
      <p className="mb-6 max-w-2xl text-sm text-[#A0B4BE]">
        {mode === 'officer' && 'Request a retirement or death benefit. An administrator must approve it before any money leaves the ledger.'}
        {mode === 'admin' && 'Approve or reject claims raised by pension officers. Approval pays the full balance and closes the account.'}
        {mode === 'auditor' && 'Read-only view of every benefit claim and who it was paid to.'}
      </p>
      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      {mode === 'officer' && (
        <form onSubmit={request} className="settings-card mb-6 flex flex-wrap items-end gap-3 p-6">
          <select className={inputClass} required value={memberId} onChange={(e) => setMemberId(e.target.value)}>
            <option value="">Select member…</option>
            {members.map((m) => (
              <option key={m.id} value={m.id}>{m.full_name} ({m.membership_number})</option>
            ))}
          </select>
          <select className={inputClass} value={claimType} onChange={(e) => setClaimType(e.target.value)}>
            <option value="retirement">Retirement</option>
            <option value="death">Death</option>
          </select>
          <button type="submit" disabled={busy === 'new'} className="rounded-xl bg-[#F3E308] px-5 py-2.5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-40">
            {busy === 'new' ? 'Requesting…' : 'Request claim'}
          </button>
        </form>
      )}

      <div className="settings-card overflow-x-auto p-2">
        <table className="data-table">
          <thead>
            <tr><th>Reference</th><th>Member</th><th>Type</th><th>Status</th><th>Amount</th><th>Requested</th><th /></tr>
          </thead>
          <tbody>
            {claims.length === 0 && <tr><td colSpan={7} className="text-[#6C8494]">No claims yet.</td></tr>}
            {claims.map((c) => (
              <React.Fragment key={c.id}>
                <tr>
                  <td>{c.reference}</td>
                  <td>{c.member_name}<span className="block text-xs text-[#6C8494]">{c.membership_number}</span></td>
                  <td className="capitalize">{c.claim_type}</td>
                  <td><span className={`status-pill ${STATUS_CLASS[c.status]}`}>{c.status}</span></td>
                  <td>{c.gross_amount ? formatMoney(c.gross_amount) : '—'}</td>
                  <td>{formatDateTime(c.requested_at)}</td>
                  <td className="whitespace-nowrap text-right">
                    {mode === 'admin' && c.status === 'pending' && (
                      <>
                        <button type="button" disabled={busy === c.id} onClick={() => decide(c, true)} className="mr-3 text-xs font-semibold text-[#F3E308] hover:underline">Approve</button>
                        <button type="button" disabled={busy === c.id} onClick={() => decide(c, false)} className="text-xs text-red-300 hover:underline">Reject</button>
                      </>
                    )}
                  </td>
                </tr>
                {(c.payouts.length > 0 || c.rejection_reason) && (
                  <tr>
                    <td colSpan={7} className="text-xs text-[#A0B4BE]">
                      {c.rejection_reason && <>Rejected: {c.rejection_reason}</>}
                      {c.payouts.map((p, i) => (
                        <span key={i} className="mr-4">{p.payee_name} ({p.share_percent}%): {formatMoney(p.amount)}</span>
                      ))}
                    </td>
                  </tr>
                )}
              </React.Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
};

export default BenefitClaimsPage;
