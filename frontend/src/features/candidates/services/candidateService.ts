import { api } from '../../../services/api';

import type {
  Candidate,
  CandidateCreate,
  CandidateFilters,
  CandidateListResponse,
  CandidateUpdate,
  Resume,
} from '../types/candidate';

export async function getCandidates(
  filters: CandidateFilters = {},
): Promise<CandidateListResponse> {
  const { data } = await api.get<CandidateListResponse>(
    '/api/v1/candidates/',
    { params: filters },
  );

  return data;
}

export async function getCandidate(candidateId: string): Promise<Candidate> {
  const { data } = await api.get<Candidate>(
    `/api/v1/candidates/${candidateId}`,
  );

  return data;
}

export async function createCandidate(
  payload: CandidateCreate,
): Promise<Candidate> {
  const { data } = await api.post<Candidate>(
    '/api/v1/candidates/',
    payload,
  );

  return data;
}

export async function updateCandidate(
  candidateId: string,
  payload: CandidateUpdate,
): Promise<Candidate> {
  const { data } = await api.patch<Candidate>(
    `/api/v1/candidates/${candidateId}`,
    payload,
  );

  return data;
}

export async function uploadResume(
  candidateId: string,
  file: File,
): Promise<Resume> {
  const formData = new FormData();
  formData.append('file', file);

  const { data } = await api.post<Resume>(
    `/api/v1/candidates/${candidateId}/resumes`,
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    },
  );

  return data;
}

export async function getCandidateResumes(
  candidateId: string,
): Promise<Resume[]> {
  const { data } = await api.get<Resume[]>(
    `/api/v1/candidates/${candidateId}/resumes`,
  );

  return data;
}