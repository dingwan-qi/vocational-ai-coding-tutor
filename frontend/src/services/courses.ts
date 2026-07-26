import { get } from './request';
import type { Course } from '@/types/models';
import type { CourseQuery } from '@/types/api';
import type { PaginatedResult } from '@/types/models';

export const courseService = {
  list(params?: CourseQuery) {
    return get<PaginatedResult<Course>>('/courses', params as Record<string, unknown>);
  },

  getById(id: string) {
    return get<Course>(`/courses/${id}`);
  },
};
