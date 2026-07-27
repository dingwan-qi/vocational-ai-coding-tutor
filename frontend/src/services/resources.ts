import { get } from './request';
import type { Resource } from '@/types/models';
import type { PaginatedResult } from '@/types/models';

export const resourceService = {
  list(params?: { courseId?: string; keyword?: string; page?: number; pageSize?: number }) {
    return get<PaginatedResult<Resource>>('/resources', params as Record<string, unknown>);
  },
};
