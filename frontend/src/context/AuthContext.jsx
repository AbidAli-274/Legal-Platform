import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import * as authApi from "../api/auth";
import { setUnauthorizedHandler } from "../api/client";
import { getToken, setToken } from "../lib/storage";

const USER_KEY = "legal.user";
const AuthContext = createContext(null);

function readUser() {
  try {
    return getToken() ? JSON.parse(window.localStorage.getItem(USER_KEY)) : null;
  } catch {
    return null;
  }
}

function writeUser(user) {
  try {
    if (user) window.localStorage.setItem(USER_KEY, JSON.stringify(user));
    else window.localStorage.removeItem(USER_KEY);
  } catch {
    /* ignore */
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readUser);

  const signOut = useCallback(() => {
    setToken(null);
    writeUser(null);
    setUser(null);
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(signOut);
  }, [signOut]);

  const signIn = useCallback(async (email, password) => {
    const result = await authApi.login(email, password);
    setToken(result.token);
    const nextUser = { email: result.email, isStaff: result.is_staff };
    writeUser(nextUser);
    setUser(nextUser);
    return nextUser;
  }, []);

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } catch {
      /* the token may already be invalid; sign out locally either way */
    }
    signOut();
  }, [signOut]);

  const value = useMemo(() => ({ user, signIn, logout }), [user, signIn, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside <AuthProvider>");
  return context;
}
