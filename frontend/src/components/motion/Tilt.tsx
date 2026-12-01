import React, { useRef } from 'react';
import { useMotionOk } from '@/store/AccessibilityContext';
import { cn } from '@/lib/utils';

/** Pointer-driven 3D tilt with a moving highlight. Inert when reduced motion is on. */
const Tilt: React.FC<{ children: React.ReactNode; max?: number; className?: string }> = ({ children, max = 7, className }) => {
  const ref = useRef<HTMLDivElement>(null);
  const motionOk = useMotionOk();

  const move = (e: React.PointerEvent<HTMLDivElement>) => {
    const el = ref.current;
    if (!el || !motionOk || e.pointerType === 'touch') return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width;
    const y = (e.clientY - r.top) / r.height;
    el.style.setProperty('--tx', `${((0.5 - y) * max * 2).toFixed(2)}deg`);
    el.style.setProperty('--ty', `${((x - 0.5) * max * 2).toFixed(2)}deg`);
    el.style.setProperty('--gx', `${(x * 100).toFixed(1)}%`);
    el.style.setProperty('--gy', `${(y * 100).toFixed(1)}%`);
  };
  const leave = () => {
    const el = ref.current;
    if (!el) return;
    el.style.setProperty('--tx', '0deg');
    el.style.setProperty('--ty', '0deg');
  };

  return (
    <div ref={ref} onPointerMove={move} onPointerLeave={leave} className={cn('tilt', className)}>
      {children}
    </div>
  );
};

export default Tilt;
