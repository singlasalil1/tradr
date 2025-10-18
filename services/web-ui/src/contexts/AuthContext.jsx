import React, { createContext, useState, useContext, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

const AUTH_API_URL = import.meta.env.VITE_AUTH_API_URL || 'http://localhost:8005';

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [sessionToken, setSessionToken] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Load session from localStorage on mount
  useEffect(() => {
    const storedToken = localStorage.getItem('sessionToken');
    const storedUser = localStorage.getItem('user');

    if (storedToken && storedUser) {
      setSessionToken(storedToken);
      setUser(JSON.parse(storedUser));
      // Validate token with server
      validateSession(storedToken);
    } else {
      setLoading(false);
    }
  }, []);

  const validateSession = async (token) => {
    try {
      const response = await axios.get(`${AUTH_API_URL}/auth/me`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.data.success) {
        setUser(response.data.user);
        setLoading(false);
      } else {
        // Invalid session
        logout();
      }
    } catch (err) {
      console.error('Session validation failed:', err);
      logout();
    }
  };

  const loginWithGoogle = async (googleToken) => {
    try {
      setError(null);
      const response = await axios.post(`${AUTH_API_URL}/auth/google`, {
        token: googleToken
      });

      if (response.data.success) {
        const { session_token, user } = response.data;

        // Store in state
        setSessionToken(session_token);
        setUser(user);

        // Store in localStorage
        localStorage.setItem('sessionToken', session_token);
        localStorage.setItem('user', JSON.stringify(user));

        return { success: true };
      } else {
        throw new Error(response.data.message || 'Login failed');
      }
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message || 'Login failed';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    }
  };

  const logout = async () => {
    try {
      if (sessionToken) {
        await axios.post(`${AUTH_API_URL}/auth/logout`, {}, {
          headers: {
            'Authorization': `Bearer ${sessionToken}`
          }
        });
      }
    } catch (err) {
      console.error('Logout error:', err);
    } finally {
      // Clear state and localStorage
      setUser(null);
      setSessionToken(null);
      localStorage.removeItem('sessionToken');
      localStorage.removeItem('user');
      setLoading(false);
    }
  };

  const getAuthHeaders = () => {
    return sessionToken ? {
      'Authorization': `Bearer ${sessionToken}`
    } : {};
  };

  const value = {
    user,
    sessionToken,
    loading,
    error,
    isAuthenticated: !!user,
    loginWithGoogle,
    logout,
    getAuthHeaders
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export default AuthContext;
