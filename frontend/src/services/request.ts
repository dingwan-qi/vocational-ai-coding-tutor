import axios, { AxiosError } from 'axios';
import type { ApiResponse } from '@/types/api';
import { TOKEN_KEY, API_BASE_URL } from '@/constants';

const request = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ── 请求拦截器：注入 Token ──
request.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ── 响应拦截器：统一错误处理 ──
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
      const message = data?.message || getDefaultMessage(status);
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

function getDefaultMessage(status: number): string {
  const messages: Record<number, string> = {
    400: '请求参数错误',
    401: '请先登录',
    403: '没有访问权限',
    404: '请求的资源不存在',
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

// ── 通用请求方法 ──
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
