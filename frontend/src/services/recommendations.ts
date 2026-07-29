import { get } from './request';
import type { RecommendedTask } from '@/types/models';

interface RecommendationResponse {
  recommendations?: RecommendedTask[];
}

export const recommendationService = {
  async list(studentId: string) {
    const result = await get<RecommendedTask[] | RecommendationResponse>(`/recommendations/${studentId}`);
    return Array.isArray(result) ? result : result.recommendations || [];
  },
};
