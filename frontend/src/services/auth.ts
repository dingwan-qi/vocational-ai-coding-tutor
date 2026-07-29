import { post, get, put } from './request';
import type { LoginRequest, RegisterRequest, AuthData } from '@/types/api';
import type { User } from '@/types/models';

interface BackendUser {
  id: number | string;
  username: string;
  email: string;
  role: 'student' | 'teacher';
  realName?: string;
  isActive?: boolean;
  createdAt?: string;
}

interface BackendTokenResponse {
  accessToken: string;
  tokenType: string;
  user: BackendUser;
}

function normalizeUser(user: BackendUser): User {
  return {
    id: String(user.id),
    name: user.realName || user.username,
    email: user.email,
    role: user.role,
    createdAt: user.createdAt,
  };
}

function normalizeAuthData(data: BackendTokenResponse): AuthData {
  return {
    token: data.accessToken,
    user: normalizeUser(data.user),
  };
}

export const authService = {
  async login(data: LoginRequest) {
    const result = await post<BackendTokenResponse>('/auth/login', {
      username: data.email,
      password: data.password,
    });
    return normalizeAuthData(result);
  },

  async register(data: RegisterRequest) {
    await post<BackendUser>('/auth/register', {
      username: data.email,
      email: data.email,
      password: data.password,
      realName: data.name,
      role: 'student',
    });
    return this.login({ email: data.email, password: data.password });
  },

  async getProfile() {
    const user = await get<BackendUser>('/auth/me');
    return normalizeUser(user);
  },

  updateProfile(data: Partial<Pick<User, 'name' | 'avatar'>>) {
    return put<User>('/auth/profile', data);
  },
};
