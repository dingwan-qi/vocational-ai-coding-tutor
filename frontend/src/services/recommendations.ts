import { get } from './request';
import type { RecommendedTask } from '@/types/models';

export const recommendationService = {
  list(studentId: string) {
    return get<RecommendedTask[]>(`/recommendations/${studentId}`);
  },
};
