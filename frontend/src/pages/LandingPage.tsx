import React, { useEffect, useRef, useState } from 'react';
import { cssVars } from '@/lib/utils';
import { Link } from 'react-router-dom';
import { ArrowUpRight, ShieldCheck } from 'lucide-react';
import LedgerStack from '@/components/motion/LedgerStack';
import SlidingTabs from '@/components/motion/SlidingTabs';
import Tilt from '@/components/motion/Tilt';
import { NAV_BY_ROLE } from '@/layouts/navConfig';
import type { Role } from '@/types/api';

const ROLES: Array<{ value: Role; label: string; headline: string; body: string }> = [
  { value: 'member', label: 'Member', headline: 'Your own account, nothing else.',
    body: 'See your contributions, download statements, project your retirement and ask the assistant questions that are answered from your own records only.' },
  { value: 'officer', label: 'Pension officer', headline: 'Where records get made.',
    body: 'Register members, record contributions against employers, verify or reject them, and run projections for any member.' },
  { value: 'auditor', label: 'Auditor', headline: 'Read everything, change nothing.',
    body: 'Inspect contributions, the audit trail and reports. Auditors can look, but they cannot verify, reject or edit.' },
  { value: 'admin', label: 'Administrator', headline: 'Rules, people and oversight.',
    body: 'Manage user accounts and roles, set the pension rules within their allowed ranges, and review the audit log.' },
];

const STEPS = [
  { title: 'Recorded', text: 'An officer enters the contribution against a member and employer.' },
  { title: 'Verified', text: 'Only a verified contribution counts. Rejected ones stay on record.' },
  { title: 'Posted', text: 'Verified contributions become ledger transactions with an audit entry.' },
  { title: 'Derived', text: 'Balances and projections are calculated from the ledger, never typed in.' },
];

function useInView<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [seen, setSeen] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof IntersectionObserver === 'undefined') return setSeen(true);
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setSeen(true); io.disconnect(); } }, { threshold: 0.35 });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return [ref, seen] as const;
}

const LandingPage: React.FC = () => {
  const [role, setRole] = useState<Role>('member');
  const active = ROLES.find((r) => r.value === role)!;
  const [stepsRef, stepsSeen] = useInView<HTMLOListElement>();

  return (
    <div className="min-h-screen overflow-x-hidden bg-[#0D161A] text-white">
      <header className="relative z-20 flex items-center justify-between px-6 py-5 sm:px-10">
        <div className="flex items-center gap-3">
          <div className="brand-mark font-display text-xs font-bold">PMS</div>
          <span className="font-display text-sm font-semibold">Pension Management System</span>
        </div>
        <Link to="/login" className="btn-press rounded-full bg-[#F3E308] px-5 py-2 text-sm font-semibold text-[#142229]">Sign in</Link>
      </header>

      <section className="relative mx-auto grid max-w-7xl items-center gap-4 px-6 pb-20 pt-6 sm:px-10 lg:min-h-[calc(100vh-84px)] lg:grid-cols-[1fr_1.05fr]">
        <div className="pointer-events-none absolute inset-0 -z-0" style={{ background: 'radial-gradient(55% 55% at 78% 35%, rgba(44,76,92,.55), transparent 70%)' }} />
        <div className="relative z-10">
          <h1 className="hero-in font-display text-[clamp(2.5rem,6vw,4.9rem)] font-semibold leading-[1.02] tracking-[-0.035em]" style={{ ...cssVars({ '--d': '1.1s' }) }}>
            Every balance, traced to a verified contribution.
          </h1>
          <p className="hero-in mt-6 max-w-xl text-base leading-relaxed text-[#A0B4BE]" style={{ ...cssVars({ '--d': '1.3s' }) }}>
            PMS records each contribution, checks it, and works out a member’s balance and retirement projection from the ledger. Every role sees only what it needs.
          </p>
          <div className="hero-in mt-9 flex flex-wrap items-center gap-3" style={{ ...cssVars({ '--d': '1.5s' }) }}>
            <Link to="/login" className="btn-press inline-flex items-center gap-2 rounded-xl bg-[#F3E308] px-6 py-3.5 text-sm font-semibold text-[#142229]">
              Sign in to your portal <ArrowUpRight className="h-4 w-4" />
            </Link>
            <a href="#roles" className="rounded-xl border border-[#243C47] px-6 py-3.5 text-sm font-medium text-[#E8F2F6] transition-colors hover:border-[#F3E308] hover:text-[#F3E308]">
              See what each role gets
            </a>
          </div>
        </div>

        <div className="relative flex min-h-[420px] items-center justify-center lg:min-h-[600px]">
          <div className="floor-grid" aria-hidden="true" />
          <LedgerStack size="lg" className="max-w-full scale-[.72] sm:scale-90 lg:scale-100" />
          <div className="hero-in absolute bottom-2 left-0 sm:bottom-6 sm:left-4" style={{ ...cssVars({ '--d': '1.8s' }) }}>
            <Tilt>
              <div className="rounded-2xl border border-[#2F4A57] bg-[#111D23]/90 p-4 shadow-2xl backdrop-blur" style={{ minWidth: 250 }}>
                <p className="text-xs text-[#A0B4BE]">Ledger entry</p>
                <ul className="mt-2 space-y-1.5 text-sm text-white">
                  <li className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-full bg-[#F3E308]" /> Contribution recorded</li>
                  <li className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-full bg-[#F3E308]" /> Verified by a pension officer</li>
                  <li className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-full bg-[#F3E308]" /> Posted to the member’s ledger</li>
                </ul>
                <p className="mt-3 flex items-center gap-1.5 text-[11px] text-[#6C8494]"><ShieldCheck className="h-3.5 w-3.5" /> Balance = the sum of ledger entries</p>
              </div>
            </Tilt>
          </div>
        </div>
      </section>

      <section id="roles" className="mx-auto max-w-7xl scroll-mt-6 px-6 py-20 sm:px-10">
        <h2 className="max-w-2xl font-display text-3xl font-semibold tracking-[-0.02em] sm:text-4xl">Four roles. Each one sees a different slice of the same ledger.</h2>
        <SlidingTabs className="mt-8" ariaLabel="Roles" idPrefix="role" panelId="role-panel" tabs={ROLES.map((r) => ({ value: r.value, label: r.label }))} value={role} onChange={(v) => setRole(v)} />
        <div id="role-panel" role="tabpanel" aria-labelledby={`role-${role}`} key={role} className="panel-flip mt-8 grid gap-6 lg:grid-cols-[1.1fr_1fr]">
          <div className="settings-card">
            <h3 className="font-display text-2xl font-semibold text-white">{active.headline}</h3>
            <p className="mt-3 max-w-prose leading-relaxed text-[#A0B4BE]">{active.body}</p>
          </div>
          <div className="settings-card">
            <p className="text-sm font-medium text-[#A0B4BE]">Screens in this portal</p>
            <ul className="mt-4 flex flex-wrap gap-2">
              {NAV_BY_ROLE[active.value].map((n) => (
                <li key={n.path} className="rounded-full border border-[#243C47] px-3.5 py-1.5 text-sm text-[#E8F2F6]">{n.label}</li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-6 pb-24 sm:px-10">
        <h2 className="max-w-2xl font-display text-3xl font-semibold tracking-[-0.02em] sm:text-4xl">How a balance gets made.</h2>
        <ol ref={stepsRef} className={`relative mt-12 grid gap-8 md:grid-cols-4 ${stepsSeen ? 'in-view' : ''}`}>
          <span className="draw-line absolute left-0 right-0 top-[9px] hidden h-px bg-[#F3E308]/60 md:block" aria-hidden="true" />
          {STEPS.map((s, i) => (
            <li key={s.title} className="relative">
              <span className="step-dot relative z-10 block h-[19px] w-[19px] rounded-full border-2 border-[#F3E308] bg-[#0D161A]" style={{ ...cssVars({ '--n': i }) }} aria-hidden="true" />
              <h3 className="mt-5 font-display text-lg font-semibold">{i + 1}. {s.title}</h3>
              <p className="mt-2 max-w-[28ch] text-sm leading-relaxed text-[#A0B4BE]">{s.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <footer className="border-t border-[#1C2F38] px-6 py-8 text-center text-xs text-[#6C8494] sm:px-10">
        {import.meta.env.VITE_FOOTER_NOTE || 'Pension Management System'}
      </footer>
    </div>
  );
};

export default LandingPage;
