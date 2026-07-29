import { useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/authStore';
import { useAppStore } from '@/stores/appStore';
import { authService } from '@/services/auth';
import type { LoginRequest, RegisterRequest } from '@/types/api';

export function useAuth() {
  const { token, user, isAuthenticated, isLoading, setAuth, setUser, logout: clearAuth, clearError } = useAuthStore();
  const addToast = useAppStore((s) => s.addToast);
  const navigate = useNavigate();

  const login = useCallback(
    async (data: LoginRequest) => {
      clearError();
      const result = await authService.login(data);
      setAuth(result.token, result.user);
      addToast('success', `欢迎回来，${result.user.name}！`);
      navigate('/');
    },
    [setAuth, clearError, addToast, navigate],
  );

  const register = useCallback(
    async (data: RegisterRequest) => {
      clearError();
      const result = await authService.register(data);
      setAuth(result.token, result.user);
      addToast('success', '注册成功！欢迎加入学习。');
      navigate('/');
    },
    [setAuth, clearError, addToast, navigate],
  );

  const logout = useCallback(() => {
    clearAuth();
    addToast('info', '已退出登录');
    navigate('/login');
  }, [clearAuth, addToast, navigate]);

  return { token, user, isAuthenticated, isLoading, login, register, logout, setUser, clearError };
}
