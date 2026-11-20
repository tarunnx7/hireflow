import {
  useCallback,
  useEffect,
  useState,
  type ReactNode,
} from 'react';

import { tokenStorage } from '../services/tokenStorage';
import {
  fetchCurrentUser,
  loginUser,
  registerUser,
} from '../services/authService';

import { AuthContext } from './auth-context';

import type {
  LoginRequest,
  SignupRequest,
  User,
} from '../types/auth';

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const logout = useCallback(() => {
    tokenStorage.clear();
    setUser(null);
  }, []);

  useEffect(() => {
    let active = true;

    const restoreSession = async () => {
      const accessToken = tokenStorage.getAccessToken();

      if (!accessToken) {
        if (active) setIsLoading(false);
        return;
      }

      try {
        const currentUser = await fetchCurrentUser();

        if (active) {
          setUser(currentUser);
        }
      } catch {
        tokenStorage.clear();

        if (active) {
          setUser(null);
        }
      } finally {
        if (active) {
          setIsLoading(false);
        }
      }
    };

    const handleUnauthorized = () => {
      if (active) {
        setUser(null);
        setIsLoading(false);
      }
    };

    window.addEventListener(
      'hireflow:unauthorized',
      handleUnauthorized,
    );

    void restoreSession();

    return () => {
      active = false;

      window.removeEventListener(
        'hireflow:unauthorized',
        handleUnauthorized,
      );
    };
  }, []);

  const establishSession = (
    accessToken: string,
    refreshToken: string,
    authenticatedUser: User,
  ) => {
    tokenStorage.setTokens(accessToken, refreshToken);
    setUser(authenticatedUser);
  };

  const login = async (credentials: LoginRequest) => {
    setIsLoading(true);

    try {
      const response = await loginUser(credentials);

      establishSession(
        response.access_token,
        response.refresh_token,
        response.user,
      );
    } finally {
      setIsLoading(false);
    }
  };

  const signup = async (payload: SignupRequest) => {
    setIsLoading(true);

    try {
      const response = await registerUser(payload);

      establishSession(
        response.access_token,
        response.refresh_token,
        response.user,
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: user !== null,
        isLoading,
        login,
        signup,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}