import { get, post } from './request';
import type { AIDiagnosis, ChatMessage, LearningReview } from '@/types/models';
import type { ChatRequest } from '@/types/api';

export const aiService = {
  getDiagnosis(submissionId: string) {
    return get<AIDiagnosis>(`/ai/diagnose/${submissionId}`);
  },

  chat(data: ChatRequest) {
    return post<ChatMessage>('/ai/chat', data);
  },

  getHistory(studentId: string, submissionId?: string) {
    return get<ChatMessage[]>(`/ai/chat/history/${studentId}`, submissionId ? { submissionId } : undefined);
  },

  getReview(submissionId: string) {
    return get<LearningReview>(`/ai/review/${submissionId}`);
  },
};
