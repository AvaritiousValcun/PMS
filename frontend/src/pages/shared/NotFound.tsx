import React from 'react';
import { Link } from 'react-router-dom';

const NotFound: React.FC = () => (
  <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-[#0D161A] text-center text-white">
    <p className="text-sm uppercase tracking-[0.2em] text-[#F3E308]">404</p>
    <h1 className="font-display text-2xl font-semibold">Page not found</h1>
    <Link to="/" className="text-sm text-[#F3E308] underline underline-offset-4">
      Back to home
    </Link>
  </div>
);

export default NotFound;
