import axios, { AxiosError } from 'axios';
import type { ApiResponse } from '@/types/api';
import { TOKEN_KEY, API_BASE_URL } from '@/constants';

const request = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

request.interceptors.request.use((config) => {
  const token = readToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

request.interceptors.response.use(
  (response) => {
    const data = response.data as ApiResponse;
    if (data.code !== 200) {
      return Promise.reject(new ApiError(data.code, data.message));
    }
    return response;
  },
  (error: AxiosError<ApiResponse>) => {
    if (error.response) {
      const { status, data } = error.response;
      const message = extractErrorMessage(data) || getDefaultMessage(status);
      if (status === 401) {
        localStorage.removeItem(TOKEN_KEY);
        window.location.hash = '#/login';
      }
      return Promise.reject(new ApiError(status, message));
    }
    if (error.code === 'ECONNABORTED') {
      return Promise.reject(new ApiError(0, '请求超时，请稍后重试'));
    }
    return Promise.reject(new ApiError(0, '网络连接异常，请检查网络'));
  },
);

function readToken(): string {
  const rawToken = localStorage.getItem(TOKEN_KEY);
  if (!rawToken) return '';

  try {
    const parsed = JSON.parse(rawToken);
    return typeof parsed === 'string' ? parsed : rawToken;
  } catch {
    return rawToken;
  }
}

function extractErrorMessage(data: unknown): string {
  if (!data || typeof data !== 'object') return '';

  const payload = data as {
    message?: unknown;
    detail?: unknown;
  };

  if (typeof payload.message === 'string' && payload.message) {
    return payload.message;
  }

  if (typeof payload.detail === 'string' && payload.detail) {
    return payload.detail;
  }

  if (Array.isArray(payload.detail) && payload.detail.length > 0) {
    const first = payload.detail[0] as { loc?: unknown[]; msg?: unknown };
    const field = Array.isArray(first.loc) ? first.loc[first.loc.length - 1] : '';
    const msg = typeof first.msg === 'string' ? first.msg : '';
    return field && msg ? `${String(field)}: ${msg}` : msg;
  }

  return '';
}

function getDefaultMessage(status: number): string {
  const messages: Record<number, string> = {
    400: '请求参数错误',
    401: '请先登录',
    403: '没有访问权限',
    404: '请求的资源不存在',
    422: '请求参数格式不正确',
    500: '服务器内部错误',
  };
  return messages[status] || '未知错误';
}

export class ApiError extends Error {
  code: number;

  constructor(code: number, message: string) {
    super(message);
    this.code = code;
    this.name = 'ApiError';
  }
}

export async function get<T>(url: string, params?: Record<string, unknown>): Promise<T> {
  const response = await request.get<ApiResponse<T>>(url, { params });
  return response.data.data;
}

export async function post<T>(url: string, data?: unknown): Promise<T> {
  const response = await request.post<ApiResponse<T>>(url, data);
  return response.data.data;
}

export async function put<T>(url: string, data?: unknown): Promise<T> {
  const response = await request.put<ApiResponse<T>>(url, data);
  return response.data.data;
}

export async function del<T>(url: string): Promise<T> {
  const response = await request.delete<ApiResponse<T>>(url);
  return response.data.data;
}

export default request;
