import React, { useEffect, useRef } from 'react';
import { cssVars } from '@/lib/utils';
import { useMotionOk } from '@/store/AccessibilityContext';

const YEARS = ['2020', '2021', '2022', '2023', '2024', '2025', '2026'];

interface Props {
  /** lg for the landing hero, md beside the sign-in form. */
  size?: 'lg' | 'md';
  /** Plates pull together while a request is in flight (sign-in). */
  sealed?: boolean;
  className?: string;
}

const DIM = { lg: { w: 380, h: 270, gap: 44 }, md: { w: 300, h: 214, gap: 34 } } as const;

/**
 * One plate per contribution year, stacked into a fund. Plates drop in once on load,
 * then the stack follows the pointer and the page scroll. Decorative: aria-hidden.
 */
const LedgerStack: React.FC<Props> = ({ size = 'lg', sealed = false, className }) => {
  const stack = useRef<HTMLDivElement>(null);
  const motionOk = useMotionOk();
  const { w, h, gap } = DIM[size];
  const n = YEARS.length;

  useEffect(() => {
    const el = stack.current;
    if (!el) return;
    const BASE_RX = 58;
    const BASE_RZ = -32;
    let tx = 0, ty = 0, cx = 0, cy = 0, scroll = 0, raf = 0;

    const loop = () => {
      cx += (tx - cx) * 0.07;
      cy += (ty - cy) * 0.07;
      el.style.setProperty('--rx', `${BASE_RX - cy * 9}deg`);
      el.style.setProperty('--rz', `${BASE_RZ + cx * 16 + scroll * 0.04}deg`);
      raf = requestAnimationFrame(loop);
    };
    const onMove = (e: PointerEvent) => {
      tx = e.clientX / window.innerWidth - 0.5;
      ty = e.clientY / window.innerHeight - 0.5;
    };
    const onScroll = () => { scroll = Math.min(window.scrollY, 900); };

    if (!motionOk) {
      el.style.setProperty('--rx', `${BASE_RX}deg`);
      el.style.setProperty('--rz', `${BASE_RZ}deg`);
      return;
    }
    window.addEventListener('pointermove', onMove, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    raf = requestAnimationFrame(loop);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('scroll', onScroll);
    };
  }, [motionOk]);

  return (
    <div className={`ledger-scene ${className ?? ''}`} aria-hidden="true" style={{ width: w * 1.25, height: h * 1.7 }}>
      <div ref={stack} className="ledger-stack" style={{ width: w, height: h, ...cssVars({ '--gap': `${sealed ? 6 : gap}px` }) }}>
        <div className="ledger-shadow" />
        {YEARS.map((year, i) => {
          const scale = 1 - i * 0.05; // bottom plate is the widest
          const top = i === n - 1;
          return (
            <div key={year} className="plate-drop" style={{ ...cssVars({ '--i': i }) }}>
              <div
                className={`plate-face ${top ? 'plate-top' : ''}`}
                style={{ ...cssVars({ '--i': i }), width: w * scale, height: h * scale, marginLeft: -(w * scale) / 2, marginTop: -(h * scale) / 2 }}
              >
                <span className="plate-label">{top ? `${year} · now` : year}</span>
                <span className="plate-ticks" />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default LedgerStack;
