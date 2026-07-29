import { get, post } from './request';
import type { Submission, EvaluationResult } from '@/types/models';
import type { SubmissionRequest, SubmissionQuery } from '@/types/api';
import type { PaginatedResult } from '@/types/models';

export const submissionService = {
  create(data: SubmissionRequest) {
    return post<Submission>('/submissions', data);
  },

  list(params?: SubmissionQuery) {
    return get<PaginatedResult<Submission>>('/submissions', params as Record<string, unknown>);
  },

  getById(id: string) {
    return get<Submission>(`/submissions/${id}`);
  },

  getEvaluation(submissionId: string) {
    return get<EvaluationResult>(`/submissions/${submissionId}/evaluation`);
  },
};
