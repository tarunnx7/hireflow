import { api } from '../../../services/api';

import type {
  CreateJobRequest,
  Job,
  JobFilters,
  JobListResponse,
  UpdateJobRequest,
} from '../types/job';

export async function getJobs(
  filters: JobFilters = {},
): Promise<JobListResponse> {
  const { data } = await api.get<JobListResponse>('/api/v1/jobs/', {
    params: filters,
  });

  return data;
}

export async function getJobById(jobId: string): Promise<Job> {
  const { data } = await api.get<Job>(`/api/v1/jobs/${jobId}`);
  return data;
}

export async function createJob(payload: CreateJobRequest): Promise<Job> {
  const { data } = await api.post<Job>('/api/v1/jobs/', payload);
  return data;
}

export async function updateJob(
  jobId: string,
  payload: UpdateJobRequest,
): Promise<Job> {
  const { data } = await api.patch<Job>(
    `/api/v1/jobs/${jobId}`,
    payload,
  );

  return data;
}

export async function publishJob(jobId: string): Promise<Job> {
  const { data } = await api.post<Job>(
    `/api/v1/jobs/${jobId}/publish`,
  );

  return data;
}

export async function closeJob(jobId: string): Promise<Job> {
  const { data } = await api.post<Job>(
    `/api/v1/jobs/${jobId}/close`,
  );

  return data;
}

export async function archiveJob(jobId: string): Promise<Job> {
  const { data } = await api.post<Job>(
    `/api/v1/jobs/${jobId}/archive`,
  );

  return data;
}