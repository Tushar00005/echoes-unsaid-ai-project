import { createContext, useContext, useState, useCallback } from "react";
import client from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("echoes_token"));

  const login = useCallback(async (email, password) => {
    const res = await client.post("/auth/login", { email, password });
    localStorage.setItem("echoes_token", res.data.access_token);
    setToken(res.data.access_token);
  }, []);

  const register = useCallback(async (name, email, password) => {
    await client.post("/auth/register", { name, email, password });
    await login(email, password);
  }, [login]);

  const logout = useCallback(() => {
    localStorage.removeItem("echoes_token");
    setToken(null);
  }, []);

  return (
    <AuthContext.Provider value={{ token, isAuthenticated: !!token, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
