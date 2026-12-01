// Money values arrive from the API as exact decimal strings (see API_DOCUMENTATION.md).
// Never round-trip them through Number for storage — only for display formatting.
export const CURRENCY: string = import.meta.env.VITE_CURRENCY || 'KES';

export function formatMoney(value: string | number | undefined | null): string {
  const n = Number(value ?? 0);
  if (Number.isNaN(n)) return value ? String(value) : `${CURRENCY} 0.00`;
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: CURRENCY,
    minimumFractionDigits: 2,
  }).format(n);
}

export function formatDateTime(iso: string | undefined | null): string {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
}
