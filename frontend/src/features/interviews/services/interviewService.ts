import { api } from '../../../services/api';

import type {
  Interview,
  InterviewCreate,
  InterviewFilters,
  InterviewListResponse,
  InterviewUpdate,
} from '../types/interview';

export async function getInterviews(
  filters: InterviewFilters = {},
): Promise<InterviewListResponse> {
  const { data } = await api.get<InterviewListResponse>(
    '/api/v1/interviews/',
    { params: filters },
  );

  return data;
}

export async function getInterview(
  interviewId: string,
): Promise<Interview> {
  const { data } = await api.get<Interview>(
    `/api/v1/interviews/${interviewId}`,
  );

  return data;
}

export async function createInterview(
  payload: InterviewCreate,
): Promise<Interview> {
  const { data } = await api.post<Interview>(
    '/api/v1/interviews/',
    payload,
  );

  return data;
}

export async function updateInterview(
  interviewId: string,
  payload: InterviewUpdate,
): Promise<Interview> {
  const { data } = await api.patch<Interview>(
    `/api/v1/interviews/${interviewId}`,
    payload,
  );

  return data;
}