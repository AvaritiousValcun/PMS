import React, { useEffect, useRef, useState } from 'react';
import { cssVars } from '@/lib/utils';
import { createPortal } from 'react-dom';
import { Link, NavLink } from 'react-router-dom';
import { LogOut, X } from 'lucide-react';
import { useA11y } from '@/store/AccessibilityContext';
import type { NavItem } from './navConfig';

interface Props {
  open: boolean;
  onOpenChange: (v: boolean) => void;
  items: NavItem[];
  roleTitle: string;
  email: string;
  onLogout: () => void;
}

const SIZES = ['A', 'A+', 'A++', 'A+++'] as const;

/** Edge "MENU" tab plus a door-style drawer. While open, the page behind tilts back in 3D. */
const MenuDrawer: React.FC<Props> = ({ open, onOpenChange, items, roleTitle, email, onLogout }) => {
  const a11y = useA11y();
  const [mounted, setMounted] = useState(false);
  const [closing, setClosing] = useState(false);
  const closeBtn = useRef<HTMLButtonElement>(null);
  const tabBtn = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (open) {
      setMounted(true);
      setClosing(false);
      document.documentElement.dataset.drawer = 'open';
      requestAnimationFrame(() => closeBtn.current?.focus());
      return;
    }
    if (!mounted) return;
    setClosing(true);
    delete document.documentElement.dataset.drawer;
    const t = window.setTimeout(() => {
      setMounted(false);
      setClosing(false);
      tabBtn.current?.focus();
    }, 360);
    return () => window.clearTimeout(t);
  }, [open, mounted]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onOpenChange(false);
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onOpenChange]);

  useEffect(() => () => { delete document.documentElement.dataset.drawer; }, []);

  return createPortal(
    <>
      <button ref={tabBtn} type="button" className="menu-tab print:hidden" onClick={() => onOpenChange(true)} aria-haspopup="dialog" aria-expanded={open}>
        MENU
      </button>
      {mounted && (
        <>
          <div className={`drawer-scrim ${closing ? 'is-closing' : ''}`} onClick={() => onOpenChange(false)} />
          <aside className={`drawer ${closing ? 'is-closing' : ''}`} role="dialog" aria-modal="true" aria-label="Navigation and display settings">
            <div className="mb-6 flex items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="font-display text-lg font-semibold text-white">{roleTitle}</p>
                <p className="truncate text-xs text-[#A0B4BE]">{email}</p>
              </div>
              <button ref={closeBtn} type="button" onClick={() => onOpenChange(false)} aria-label="Close menu"
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#243C47] text-[#A0B4BE] transition-colors hover:border-[#F3E308] hover:text-[#F3E308]">
                <X className="h-4 w-4" />
              </button>
            </div>

            <nav aria-label="Portal sections" className="space-y-1">
              {items.map((item, i) => (
                <div key={item.path} className="drawer-item" style={{ ...cssVars({ '--n': i }) }}>
                  <NavLink to={item.path} end={item.end} className="drawer-link" onClick={() => onOpenChange(false)}>
                    {item.label}
                  </NavLink>
                </div>
              ))}
            </nav>

            <section className="drawer-item mt-8 space-y-4 border-t border-[#243C47] pt-6" style={{ ...cssVars({ '--n': items.length }) }} aria-label="Display settings">
              <h2 className="font-display text-sm font-semibold text-white">Display</h2>
              <div>
                <p className="mb-2 text-xs text-[#A0B4BE]">Text size</p>
                <div className="seg" role="group" aria-label="Text size">
                  {SIZES.map((label, i) => (
                    <button key={label} type="button" aria-pressed={a11y.textSize === i} onClick={() => a11y.setTextSize(i as 0 | 1 | 2 | 3)}>
                      {label}
                    </button>
                  ))}
                </div>
              </div>
              <div>
                <p className="mb-2 text-xs text-[#A0B4BE]">Contrast</p>
                <div className="seg" role="group" aria-label="Contrast">
                  <button type="button" aria-pressed={!a11y.highContrast} onClick={() => a11y.setHighContrast(false)}>Standard</button>
                  <button type="button" aria-pressed={a11y.highContrast} onClick={() => a11y.setHighContrast(true)}>High contrast</button>
                </div>
              </div>
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-sm text-white">Reduce motion</p>
                  <p className="text-xs text-[#A0B4BE]">Turns off tilt, 3D depth and count-ups.</p>
                </div>
                <button type="button" role="switch" aria-checked={a11y.reduceMotion} aria-label="Reduce motion" className="switch" onClick={() => a11y.setReduceMotion(!a11y.reduceMotion)} />
              </div>
            </section>

            <Link to="/change-password" onClick={() => onOpenChange(false)}
              className="drawer-item mt-auto flex items-center justify-center gap-2 rounded-xl border border-[#243C47] py-3 text-sm font-medium text-[#A0B4BE] transition-colors hover:text-white"
              style={{ ...cssVars({ '--n': items.length }) }}>
              Change password
            </Link>

            <button type="button" onClick={onLogout}
              className="drawer-item flex items-center justify-center gap-2 rounded-xl border border-[#243C47] py-3 text-sm font-medium text-[#A0B4BE] transition-colors hover:border-red-800 hover:text-red-400"
              style={{ ...cssVars({ '--n': items.length + 1 }), marginTop: '0.5rem' }}>
              <LogOut className="h-4 w-4" /> Sign out
            </button>
          </aside>
        </>
      )}
    </>,
    document.body
  );
};

export default MenuDrawer;
