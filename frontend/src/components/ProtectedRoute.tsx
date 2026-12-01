import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '@/store/AuthContext';
import type { Role } from '@/types/api';

const ProtectedRoute: React.FC<{ children: React.ReactNode; allow?: Role[] }> = ({ children, allow }) => {
  const { user, loading, primaryRole } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0D161A]">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-[#F3E308] border-t-transparent" />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  if (user.must_change_password && location.pathname !== '/change-password') {
    return <Navigate to="/change-password" replace />;
  }

  if (allow && !allow.some((r) => user.roles.includes(r))) {
    return <Navigate to={`/${primaryRole ?? 'login'}`} replace />;
  }

  return <>{children}</>;
};

export default ProtectedRoute;
