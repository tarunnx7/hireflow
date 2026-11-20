import { api } from '../../../services/api';

import type {
  InterviewerAssignment,
  InterviewerAssignmentCreate,
} from '../types/interviewerAssignment';

export async function getInterviewers(
  interviewId: string,
): Promise<InterviewerAssignment[]> {
  const response = await api.get<InterviewerAssignment[]>(
    `/api/interviews/${interviewId}/interviewers`,
  );

  return response.data;
}

export async function assignInterviewers(
  interviewId: string,
  userIds: string[],
): Promise<InterviewerAssignment[]> {
  const payload: InterviewerAssignmentCreate = {
    user_ids: userIds,
  };

  const response = await api.put<InterviewerAssignment[]>(
    `/api/interviews/${interviewId}/interviewers`,
    payload,
  );

  return response.data;
}