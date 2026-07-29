import { create } from 'zustand';
import type { User } from '@/types/models';
import { storage } from '@/utils/helpers';
import { TOKEN_KEY, USER_KEY } from '@/constants';

interface AuthState {
  token: string | null;
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  setAuth: (token: string, user: User) => void;
  setUser: (user: User) => void;
  logout: () => void;
  clearError: () => void;
  initialize: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  user: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,

  setAuth: (token, user) => {
    storage.set(TOKEN_KEY, token);
    storage.set(USER_KEY, user);
    set({ token, user, isAuthenticated: true, error: null });
  },

  setUser: (user) => {
    storage.set(USER_KEY, user);
    set({ user });
  },

  logout: () => {
    storage.remove(TOKEN_KEY);
    storage.remove(USER_KEY);
    set({ token: null, user: null, isAuthenticated: false });
  },

  clearError: () => set({ error: null }),

  initialize: () => {
    const token = storage.get<string>(TOKEN_KEY);
    const user = storage.get<User>(USER_KEY);
    set({
      token,
      user,
      isAuthenticated: !!token && !!user,
      isLoading: false,
    });
  },
}));
