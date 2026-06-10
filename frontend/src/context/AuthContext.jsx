import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { api } from '../api/client.js';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('neurodrive_token'));
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let mounted = true;
    async function hydrate() {
      if (!token) {
        setReady(true);
        return;
      }
      try {
        const profile = await api.me();
        if (mounted) setUser(profile);
      } catch {
        localStorage.removeItem('neurodrive_token');
        if (mounted) {
          setToken(null);
          setUser(null);
        }
      } finally {
        if (mounted) setReady(true);
      }
    }
    hydrate();
    return () => {
      mounted = false;
    };
  }, [token]);

  async function acceptAuth(response) {
    localStorage.setItem('neurodrive_token', response.access_token);
    setToken(response.access_token);
    setUser(response.user);
    return response.user;
  }

  async function login(payload) {
    return acceptAuth(await api.login(payload));
  }

  async function register(payload) {
    return acceptAuth(await api.register(payload));
  }

  async function updateProfile(payload) {
    const updated = await api.updateMe(payload);
    setUser(updated);
    return updated;
  }

  function logout() {
    localStorage.removeItem('neurodrive_token');
    setToken(null);
    setUser(null);
  }

  const value = useMemo(
    () => ({ ready, token, user, login, register, logout, updateProfile }),
    [ready, token, user],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth must be used inside AuthProvider');
  return value;
}
