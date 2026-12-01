import React from 'react';
import { cn } from '@/lib/utils';
import CountUp from '@/components/motion/CountUp';

interface KpiCardProps {
  label: string;
  value: string;
  hint?: string;
  tone?: 'default' | 'positive' | 'warning' | 'danger';
  icon?: React.ReactNode;
}

const TONE_CLASS: Record<NonNullable<KpiCardProps['tone']>, string> = {
  default: 'text-[#E8F2F6]',
  positive: 'text-emerald-400',
  warning: 'text-amber-400',
  danger: 'text-red-400',
};

const KpiCard: React.FC<KpiCardProps> = ({ label, value, hint, tone = 'default', icon }) => (
  <div className="kpi-card">
    <div className="flex items-start justify-between">
      <span className="financial-label">{label}</span>
      {icon && <span className="text-[#6C8494]">{icon}</span>}
    </div>
    <p className={cn('mt-2 font-display text-2xl font-semibold tracking-tight', TONE_CLASS[tone])}><CountUp text={value} />
    </p>
    {hint && <p className="mt-1 text-[11px] text-[#6C8494]">{hint}</p>}
  </div>
);

export default KpiCard;
