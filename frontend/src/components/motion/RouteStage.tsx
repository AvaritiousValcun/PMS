import React, { useLayoutEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * When the visitor crosses between top-level areas (landing → sign-in → their portal),
 * a flap lifts off the new screen in 3D. Moves inside one area keep the quieter in-page settle.
 */
const RouteStage: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { pathname } = useLocation();
  const area = pathname.split('/')[1] ?? '';
  const prev = useRef(area);
  const [flap, setFlap] = useState(0);

  useLayoutEffect(() => {
    if (prev.current !== area) {
      prev.current = area;
      setFlap((n) => n + 1);
    }
  }, [area]);

  return (
    <>
      {children}
      {flap > 0 && <div key={flap} className="route-flap" aria-hidden="true" />}
    </>
  );
};

export default RouteStage;
