import React, { useLayoutEffect, useRef, useState } from 'react';
import { cn } from '@/lib/utils';

export interface TabItem<T extends string> {
  value: T;
  label: string;
}

interface Props<T extends string> {
  tabs: TabItem<T>[];
  value: T;
  onChange: (v: T) => void;
  ariaLabel: string;
  idPrefix?: string;
  /** id of the panel these tabs control, when there is a single one. */
  panelId?: string;
  className?: string;
}

/** Tab strip whose highlight slides to the chosen tab. Arrow keys move selection. */
function SlidingTabs<T extends string>({ tabs, value, onChange, ariaLabel, idPrefix = 'tab', panelId, className }: Props<T>) {
  const wrap = useRef<HTMLDivElement>(null);
  const [box, setBox] = useState<{ left: number; width: number } | null>(null);

  useLayoutEffect(() => {
    const measure = () => {
      const el = wrap.current?.querySelector<HTMLElement>('[aria-selected="true"]');
      if (el) setBox({ left: el.offsetLeft, width: el.offsetWidth });
    };
    measure();
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, [value, tabs]);

  const onKey = (e: React.KeyboardEvent) => {
    const i = tabs.findIndex((t) => t.value === value);
    let n = i;
    if (e.key === 'ArrowRight') n = (i + 1) % tabs.length;
    else if (e.key === 'ArrowLeft') n = (i - 1 + tabs.length) % tabs.length;
    else return;
    e.preventDefault();
    onChange(tabs[n].value);
    wrap.current?.querySelectorAll<HTMLElement>('[role="tab"]')[n]?.focus();
  };

  return (
    <div ref={wrap} role="tablist" aria-label={ariaLabel} onKeyDown={onKey} className={cn('slide-tabs', className)}>
      {box && <span className="slide-tabs-ind" style={{ transform: `translateX(${box.left}px)`, width: box.width }} aria-hidden />}
      {tabs.map((t) => (
        <button
          key={t.value}
          id={`${idPrefix}-${t.value}`}
          role="tab"
          type="button"
          aria-selected={t.value === value}
          aria-controls={panelId}
          tabIndex={t.value === value ? 0 : -1}
          onClick={() => onChange(t.value)}
          className="slide-tab"
        >
          {t.label}
        </button>
      ))}
    </div>
  );
}

export default SlidingTabs;
