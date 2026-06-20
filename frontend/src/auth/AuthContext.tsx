import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { api } from '../api/client';

type User = { id: number; username: string; email: string; is_staff: boolean } | null;

type AuthContextValue = {
  user: User;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User>(null);

  async function loadMe() {
    const token = localStorage.getItem('accessToken');
    if (!token) return;
    try {
      const res = await api.get('/auth/me/');
      setUser(res.data);
    } catch {
      localStorage.removeItem('accessToken');
      localStorage.removeItem('refreshToken');
      setUser(null);
    }
  }

  useEffect(() => {
    loadMe();
  }, []);

  async function login(username: string, password: string) {
    const res = await api.post('/auth/login/', { username, password });
    localStorage.setItem('accessToken', res.data.access);
    localStorage.setItem('refreshToken', res.data.refresh);
    await loadMe();
  }

  async function register(username: string, email: string, password: string) {
    await api.post('/auth/register/', { username, email, password });
    await login(username, password);
  }

  function logout() {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    setUser(null);
  }

  const value = useMemo(() => ({ user, isAuthenticated: Boolean(user), login, register, logout }), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
