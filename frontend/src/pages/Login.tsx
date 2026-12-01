import React, { useState } from 'react';
import { cssVars } from '@/lib/utils';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, ShieldCheck } from 'lucide-react';
import { useAuth } from '@/store/AuthContext';
import LedgerStack from '@/components/motion/LedgerStack';

const fieldClass =
  'w-full rounded-xl border border-[#243C47] bg-[#0D161A] px-4 py-3 text-sm text-white outline-none transition-[border-color,box-shadow] duration-200 placeholder:text-[#4F6573] focus:border-[#F3E308] focus:shadow-[0_0_0_4px_rgba(243,227,8,0.12)]';

const Login: React.FC = () => {
  const { user, loading, login, primaryRole } = useAuth();
  const navigate = useNavigate();
  const location = useLocation() as { state?: { from?: Location } };
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [errorKey, setErrorKey] = useState(0);
  const [submitting, setSubmitting] = useState(false);

  if (!loading && user) {
    const from = (location.state?.from as any)?.pathname;
    return <Navigate to={from || `/${primaryRole}`} replace />;
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      navigate('/', { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Sign-in failed. Check your email and password.');
      setErrorKey((k) => k + 1);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="relative grid min-h-screen overflow-hidden bg-[#0D161A] lg:grid-cols-[minmax(420px,0.8fr)_1.2fr]">
      <div className="relative z-10 flex items-center justify-center p-6 sm:p-10">
        <div className="w-full max-w-md">
          <Link to="/" className="mb-10 inline-flex items-center gap-3">
            <div className="brand-mark-lg font-display text-sm font-bold">PMS</div>
            <span className="font-display text-sm font-semibold text-white">Pension Management System</span>
          </Link>

          <h1 className="hero-in font-display text-4xl font-semibold tracking-[-0.03em] text-white" style={{ ...cssVars({ '--d': '0.1s' }) }}>Sign in</h1>
          <p className="hero-in mt-2 text-sm text-[#A0B4BE]" style={{ ...cssVars({ '--d': '0.2s' }) }}>Use the account your administrator created for you.</p>

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            {error && (
              <div key={errorKey} role="alert" className="shake rounded-xl border border-red-800 bg-red-900/20 px-4 py-3 text-sm text-red-300">{error}</div>
            )}
            <div className="hero-in" style={{ ...cssVars({ '--d': '0.3s' }) }}>
              <label className="mb-1.5 block text-xs font-medium text-[#A0B4BE]" htmlFor="email">Email</label>
              <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} className={fieldClass}
                placeholder="you@pms.co.ke" required autoComplete="username" />
            </div>
            <div className="hero-in" style={{ ...cssVars({ '--d': '0.4s' }) }}>
              <label className="mb-1.5 block text-xs font-medium text-[#A0B4BE]" htmlFor="password">Password</label>
              <div className="relative">
                <input id="password" type={showPw ? 'text' : 'password'} value={password} onChange={(e) => setPassword(e.target.value)}
                  className={`${fieldClass} pr-12`} placeholder="Your password" required autoComplete="current-password" />
                <button type="button" onClick={() => setShowPw((v) => !v)} aria-label={showPw ? 'Hide password' : 'Show password'} aria-pressed={showPw}
                  className="absolute inset-y-0 right-0 flex w-12 items-center justify-center rounded-r-xl text-[#6C8494] transition-colors hover:text-[#F3E308]">
                  {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
            </div>
            <button type="submit" disabled={submitting} aria-busy={submitting}
              className={`hero-in btn-press w-full rounded-xl bg-[#F3E308] py-3 text-sm font-semibold text-[#142229] disabled:cursor-wait disabled:opacity-80 ${submitting ? 'btn-busy' : ''}`}
              style={{ ...cssVars({ '--d': '0.5s' }) }}>
              {submitting ? 'Signing in…' : 'Sign in'}
            </button>
          </form>

          <div className="mt-8 flex items-start gap-2.5 rounded-xl border border-[#1C2F38] bg-[#111D23] p-3.5 text-xs leading-relaxed text-[#A0B4BE]">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-[#6C8494]" />
            <span>There is no public sign-up. An administrator creates each account and assigns its role.</span>
          </div>
          <p className="mt-6 text-sm text-[#6C8494]"><Link to="/" className="transition-colors hover:text-white">Back to home</Link></p>
        </div>
      </div>

      <div className="relative hidden items-center justify-center lg:flex" aria-hidden="true">
        <div className="pointer-events-none absolute inset-0" style={{ background: 'radial-gradient(60% 60% at 55% 45%, rgba(44,76,92,.6), transparent 72%)' }} />
        <div className="floor-grid" />
        <LedgerStack size="md" sealed={submitting} />
      </div>
    </section>
  );
};

export default Login;
