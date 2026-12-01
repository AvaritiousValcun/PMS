import React, { useLayoutEffect, useRef, useState } from 'react';
import { NavLink, useLocation, useNavigate } from 'react-router-dom';
import { SlidersHorizontal } from 'lucide-react';
import { useAuth } from '@/store/AuthContext';
import { NAV_BY_ROLE, ROLE_TITLE, type NavItem } from './navConfig';
import MenuDrawer from './MenuDrawer';
import type { Role } from '@/types/api';

// Each page mounts its own shell, so the last highlight position is remembered here;
// the next page starts there and slides to its own tab.
let lastBox: { left: number; width: number } | null = null;

const NavPills: React.FC<{ items: NavItem[] }> = ({ items }) => {
  const wrap = useRef<HTMLElement>(null);
  const { pathname } = useLocation();
  const [box, setBox] = useState(lastBox);
  const [animate, setAnimate] = useState(false);

  useLayoutEffect(() => {
    const measure = (smooth: boolean) => {
      const el = wrap.current?.querySelector<HTMLElement>('[aria-current="page"]');
      if (!el) return setBox(null);
      const next = { left: el.offsetLeft, width: el.offsetWidth };
      const from = lastBox;
      lastBox = next;
      if (smooth && from) {
        setAnimate(false);
        setBox(from);
        requestAnimationFrame(() => requestAnimationFrame(() => { setAnimate(true); setBox(next); }));
      } else setBox(next);
    };
    measure(true);
    const onResize = () => measure(false);
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, [pathname, items]);

  return (
    <nav ref={wrap} aria-label="Portal sections" className="relative hidden items-center gap-1 lg:flex">
      {box && <span className={`nav-ind ${animate ? 'nav-ind-anim' : ''}`} style={{ transform: `translateX(${box.left}px)`, width: box.width }} aria-hidden />}
      {items.map((item) => (
        <NavLink key={item.path} to={item.path} end={item.end}
          className={({ isActive }) => `relative z-10 whitespace-nowrap rounded-full border border-transparent px-3.5 py-2 text-[13px] font-medium transition-colors ${isActive ? 'text-[#F3E308]' : 'text-[#A0B4BE] hover:text-white'}`}>
          {item.label}
        </NavLink>
      ))}
    </nav>
  );
};

const Topbar: React.FC<{ title: string }> = ({ title }) => {
  const { user, logout, primaryRole } = useAuth();
  const navigate = useNavigate();
  const [drawerOpen, setDrawerOpen] = useState(false);

  const role = (primaryRole ?? 'member') as Role;
  const items = NAV_BY_ROLE[role] ?? [];
  const initials = (user?.full_name || user?.email || '?')
    .split(/[\s@.]+/).filter(Boolean).slice(0, 2).map((s) => s[0]?.toUpperCase()).join('');

  const handleLogout = () => {
    setDrawerOpen(false);
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <>
      <header className="sticky top-0 z-40 border-b border-[#1C2F38] bg-[#0D161A]/95 backdrop-blur supports-[backdrop-filter]:bg-[#0D161A]/80">
        <div className="flex h-16 items-center justify-between gap-4 px-4 pl-9 sm:px-6 sm:pl-10">
          <div className="flex min-w-0 items-center gap-3">
            <div className="brand-mark shrink-0 font-display text-xs font-bold">PMS</div>
            <div className="min-w-0">
              <p className="truncate text-[11px] text-[#A0B4BE]">Pension portal</p>
              <h1 className="truncate font-display text-base font-semibold text-white sm:text-lg">{title}</h1>
            </div>
          </div>

          <NavPills items={items} />

          <div className="flex shrink-0 items-center gap-2">
            <button type="button" onClick={() => setDrawerOpen(true)} aria-label="Display settings" title="Display settings"
              className="flex h-9 w-9 items-center justify-center rounded-full border border-[#243C47] text-[#A0B4BE] transition-colors hover:border-[#F3E308] hover:text-[#F3E308]">
              <SlidersHorizontal className="h-4 w-4" />
            </button>
            <div className="flex items-center gap-2 rounded-full border border-[#243C47] py-1 pl-1 pr-3">
              <span className="user-avatar user-avatar-sm">{initials || 'U'}</span>
              <span className="hidden text-xs font-medium text-white sm:inline">{ROLE_TITLE[role]}</span>
            </div>
          </div>
        </div>
      </header>

      <MenuDrawer open={drawerOpen} onOpenChange={setDrawerOpen} items={items} roleTitle={ROLE_TITLE[role]}
        email={user?.email ?? ''} onLogout={handleLogout} />
    </>
  );
};

export default Topbar;
