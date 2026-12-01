import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { apiClient, getStoredToken, setStoredToken, extractErrorMessage } from '@/api/client';
import type { AuthUser, LoginResponse } from '@/types/api';

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  passwordChanged: () => void;
  primaryRole: string | null;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const hydrate = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const { data } = await apiClient.get<AuthUser>('/auth/me');
      setUser(data);
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  const login = useCallback(async (email: string, password: string) => {
    try {
      const { data } = await apiClient.post<LoginResponse>('/auth/login', { email, password });
      setStoredToken(data.access_token);
      setUser(data.user);
    } catch (err) {
      throw new Error(extractErrorMessage(err));
    }
  }, []);

  const logout = useCallback(() => {
    // end the session server-side too (token revocation); ignore failures, local sign-out always happens
    if (getStoredToken()) apiClient.post('/auth/logout').catch(() => undefined);
    setStoredToken(null);
    setUser(null);
  }, []);

  const passwordChanged = useCallback(() => {
    setUser((u) => (u ? { ...u, must_change_password: false } : u));
  }, []);

  // Role priority mirrors the backend dashboard lookup order (admin > officer > auditor > member).
  const primaryRole = useMemo(() => {
    if (!user) return null;
    for (const r of ['admin', 'officer', 'auditor', 'member']) {
      if (user.roles.includes(r as any)) return r;
    }
    return user.roles[0] ?? null;
  }, [user]);

  const value = useMemo(
    () => ({ user, loading, login, logout, passwordChanged, primaryRole }),
    [user, loading, login, logout, passwordChanged, primaryRole]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
}
