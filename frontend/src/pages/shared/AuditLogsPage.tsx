import React, { useEffect, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';
import { formatDateTime } from '@/lib/format';
import type { AuditLogEntry, Paginated } from '@/types/api';

const inputClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]';
const labelClass = 'mb-1.5 block text-xs font-medium text-[#A0B4BE]';

const AuditLogsPage: React.FC = () => {
  const [data, setData] = useState<Paginated<AuditLogEntry> | null>(null);
  const [actions, setActions] = useState<string[]>([]);
  const [action, setAction] = useState('');
  const [entityType, setEntityType] = useState('');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<number | null>(null);

  useEffect(() => {
    apiClient.get<string[]>('/audit-logs/actions').then(({ data }) => setActions(data)).catch(() => setActions([]));
  }, []);

  useEffect(() => {
    setLoading(true);
    const params: Record<string, string | number> = { page, per_page: 20 };
    if (action) params.action = action;
    if (entityType) params.entity_type = entityType;
    apiClient
      .get<Paginated<AuditLogEntry>>('/audit-logs', { params })
      .then(({ data }) => setData(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [page, action, entityType]);

  return (
    <AppShell title="Audit Logs">
      <div className="mb-4 flex flex-wrap items-end gap-3">
        <div>
          <label className={labelClass}>Action</label>
          <select className={inputClass} value={action} onChange={(e) => { setAction(e.target.value); setPage(1); }}>
            <option value="">All actions</option>
            {actions.map((a) => <option key={a} value={a}>{a}</option>)}
          </select>
        </div>
        <div>
          <label className={labelClass}>Entity type</label>
          <input className={inputClass} placeholder="e.g. contribution" value={entityType} onChange={(e) => { setEntityType(e.target.value); setPage(1); }} />
        </div>
      </div>

      {error && <div className="mb-4 rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">{error}</div>}

      <div className="chart-wrap">
        <table className="data-table">
          <thead><tr><th>Timestamp</th><th>User</th><th>Action</th><th>Entity</th><th></th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={5} className="text-center text-[#6C8494]">Loading…</td></tr>}
            {!loading && data?.items.length === 0 && (
              <tr><td colSpan={5} className="text-center text-[#6C8494]">No audit entries match these filters.</td></tr>
            )}
            {!loading && data?.items.map((l) => (
              <React.Fragment key={l.id}>
                <tr>
                  <td className="text-[#6C8494]">{formatDateTime(l.timestamp)}</td>
                  <td>{l.user_email ?? 'system'}</td>
                  <td>{l.action}</td>
                  <td>{l.entity_type ?? '—'}{l.entity_id ? ` #${l.entity_id}` : ''}</td>
                  <td>
                    {l.details && (
                      <button type="button" onClick={() => setExpanded((e) => (e === l.id ? null : l.id))} className="text-xs text-[#F3E308] hover:underline">
                        {expanded === l.id ? 'Hide' : 'Details'}
                      </button>
                    )}
                  </td>
                </tr>
                {expanded === l.id && l.details && (
                  <tr>
                    <td colSpan={5}>
                      <pre className="whitespace-pre-wrap rounded-lg bg-[#0D161A] p-3 text-xs text-[#A0B4BE]">{JSON.stringify(l.details, null, 2)}</pre>
                    </td>
                  </tr>
                )}
              </React.Fragment>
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

export default AuditLogsPage;
