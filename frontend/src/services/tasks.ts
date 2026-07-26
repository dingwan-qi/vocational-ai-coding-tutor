import { get } from './request';
import type { Task } from '@/types/models';
import type { TaskQuery } from '@/types/api';
import type { PaginatedResult } from '@/types/models';

export const taskService = {
  list(params?: TaskQuery) {
    return get<PaginatedResult<Task>>('/tasks', params as Record<string, unknown>);
  },

  getById(id: string) {
    return get<Task>(`/tasks/${id}`);
  },
};
