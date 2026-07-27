import { get } from './request';
import type { StudentProfile } from '@/types/models';

export const profileService = {
  getProfile(studentId: string) {
    return get<StudentProfile>(`/profiles/${studentId}`);
  },
};
