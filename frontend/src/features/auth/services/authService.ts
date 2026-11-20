import { api } from '../../../services/api';

import type {
  AuthResponse,
  LoginRequest,
  SignupRequest,
  User,
} from '../types/auth';

export const loginUser = async (
  credentials: LoginRequest,
): Promise<AuthResponse> => {
  const response = await api.post<AuthResponse>(
    '/api/v1/auth/login',
    credentials,
  );

  return response.data;
};

export const registerUser = async (
  payload: SignupRequest,
): Promise<AuthResponse> => {
  const response = await api.post<AuthResponse>(
    '/api/v1/auth/register',
    payload,
  );

  return response.data;
};

export const fetchCurrentUser = async (): Promise<User> => {
  const response = await api.get<User>('/api/v1/users/me');

  return response.data;
};