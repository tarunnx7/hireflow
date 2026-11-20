export interface User {
  id: string;
  full_name: string;
  email: string;
  role: 'ADMIN' | 'RECRUITER' | 'HIRING_MANAGER' | string;
  organization_id: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  organization_name: string;
  full_name: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface RefreshResponse {
  access_token: string;
  token_type: string;
}

export interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  signup: (data: SignupRequest) => Promise<void>;
  logout: () => void;
}