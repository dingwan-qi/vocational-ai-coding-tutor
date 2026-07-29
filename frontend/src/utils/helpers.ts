// ── 生成唯一 ID ──
export function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2);
}

// ── 延迟函数 ──
export function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// ── 本地存储封装 ──
export const storage = {
  get<T>(key: string): T | null {
    try {
      const value = localStorage.getItem(key);
      return value ? (JSON.parse(value) as T) : null;
    } catch {
      return null;
    }
  },
  set<T>(key: string, value: T): void {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // storage full or unavailable
    }
  },
  remove(key: string): void {
    try {
      localStorage.removeItem(key);
    } catch {
      // ignore
    }
  },
};

// ── 代码缓存 ──
export function getCachedCode(taskId: string): string | null {
  return storage.get<string>(`code_cache_${taskId}`);
}

export function setCachedCode(taskId: string, code: string): void {
  storage.set(`code_cache_${taskId}`, code);
}

export function clearCachedCode(taskId: string): void {
  storage.remove(`code_cache_${taskId}`);
}

// ── 文本截断 ──
export function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}
