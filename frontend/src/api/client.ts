import axios from 'axios';

// In dev, Vite proxies /api -> http://localhost:5000 (see vite.config.ts).
// In production, set VITE_API_BASE_URL at build time to point at the deployed backend.
const baseURL = (import.meta.env.VITE_API_BASE_URL as string | undefined) || '/api/v1';

export const apiClient = axios.create({ baseURL });

const TOKEN_KEY = 'pms_access_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

apiClient.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Centralised 401 handling: clear the stale token and bounce to /login.
// Individual requests still get their rejected promise so callers can show errors.
apiClient.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error?.response?.status === 401) {
      setStoredToken(null);
      if (window.location.pathname !== '/login') {
        window.location.assign('/login');
      }
    }
    return Promise.reject(error);
  }
);

export function extractErrorMessage(err: unknown): string {
  const anyErr = err as any;
  const data = anyErr?.response?.data;
  if (data?.errors) {
    return Object.values(data.errors).join(' ');
  }
  if (data?.message) return data.message as string;
  if (anyErr?.message) return anyErr.message as string;
  return 'Something went wrong. Please try again.';
}
