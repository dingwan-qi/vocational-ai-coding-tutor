import { post, get, put } from './request';
import type { LoginRequest, RegisterRequest, AuthData } from '@/types/api';
import type { User } from '@/types/models';

export const authService = {
  login(data: LoginRequest) {
    return post<AuthData>('/auth/login', data);
  },

  register(data: RegisterRequest) {
    return post<AuthData>('/auth/register', data);
  },

  getProfile() {
    return get<User>('/auth/profile');
  },

  updateProfile(data: Partial<Pick<User, 'name' | 'avatar'>>) {
    return put<User>('/auth/profile', data);
  },
};
