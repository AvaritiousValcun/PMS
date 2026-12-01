import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';

export interface A11yPrefs {
  textSize: 0 | 1 | 2 | 3;
  highContrast: boolean;
  reduceMotion: boolean;
}

interface A11yValue extends A11yPrefs {
  setTextSize: (n: A11yPrefs['textSize']) => void;
  setHighContrast: (v: boolean) => void;
  setReduceMotion: (v: boolean) => void;
}

const KEY = 'pms.a11y';
const systemReduces = () =>
  typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

function load(): A11yPrefs {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) return { textSize: 0, highContrast: false, reduceMotion: false, ...JSON.parse(raw) };
  } catch {
    /* storage unavailable: fall through to defaults */
  }
  return { textSize: 0, highContrast: false, reduceMotion: systemReduces() };
}

const Ctx = createContext<A11yValue | null>(null);

export const AccessibilityProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [prefs, setPrefs] = useState<A11yPrefs>(load);

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.text = String(prefs.textSize);
    root.dataset.contrast = prefs.highContrast ? 'high' : 'standard';
    root.dataset.motion = prefs.reduceMotion ? 'reduced' : 'full';
    try {
      localStorage.setItem(KEY, JSON.stringify(prefs));
    } catch {
      /* ignore */
    }
  }, [prefs]);

  const setTextSize = useCallback((textSize: A11yPrefs['textSize']) => setPrefs((p) => ({ ...p, textSize })), []);
  const setHighContrast = useCallback((highContrast: boolean) => setPrefs((p) => ({ ...p, highContrast })), []);
  const setReduceMotion = useCallback((reduceMotion: boolean) => setPrefs((p) => ({ ...p, reduceMotion })), []);

  const value = useMemo(
    () => ({ ...prefs, setTextSize, setHighContrast, setReduceMotion }),
    [prefs, setTextSize, setHighContrast, setReduceMotion]
  );
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
};

export function useA11y(): A11yValue {
  const v = useContext(Ctx);
  if (!v) throw new Error('useA11y must be used inside AccessibilityProvider');
  return v;
}

/** True when decorative motion (3D tilt, count-ups, parallax) is allowed. */
export function useMotionOk(): boolean {
  return !useA11y().reduceMotion;
}
