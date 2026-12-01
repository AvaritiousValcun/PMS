import React, { useEffect, useRef, useState } from 'react';
import { useMotionOk } from '@/store/AccessibilityContext';

const NUM = /-?\d[\d,]*(?:\.\d+)?/;

/** Animates the first number inside a formatted string (e.g. a formatted currency amount) and keeps the rest intact. */
const CountUp: React.FC<{ text: string; duration?: number; delay?: number }> = ({ text, duration = 1100, delay = 0 }) => {
  const motionOk = useMotionOk();
  const [shown, setShown] = useState(text);
  const raf = useRef(0);

  useEffect(() => {
    const m = NUM.exec(text);
    if (!m || !motionOk) {
      setShown(text);
      return;
    }
    const raw = m[0];
    const target = parseFloat(raw.replace(/,/g, ''));
    if (!Number.isFinite(target) || target === 0) {
      setShown(text);
      return;
    }
    const decimals = raw.includes('.') ? raw.split('.')[1].length : 0;
    const grouped = raw.includes(',');
    const fmt = (n: number) =>
      grouped
        ? n.toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
        : n.toFixed(decimals);
    const before = text.slice(0, m.index);
    const after = text.slice(m.index + raw.length);
    let start = 0;
    const tick = (t: number) => {
      if (!start) start = t;
      const p = Math.min(1, Math.max(0, (t - start - delay) / duration));
      const eased = 1 - Math.pow(1 - p, 4);
      setShown(before + fmt(target * eased) + after);
      if (p < 1) raf.current = requestAnimationFrame(tick);
    };
    raf.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf.current);
  }, [text, motionOk, duration, delay]);

  return (
    <>
      <span className="tabular-nums" aria-hidden="true">{shown}</span>
      <span className="sr-only">{text}</span>
    </>
  );
};

export default CountUp;
