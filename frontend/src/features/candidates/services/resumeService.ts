import { api } from '../../../services/api';
import type {
  Resume,
  ResumeListResponse,
  ResumeUploadResponse,
} from '../types/resume';

export async function getCandidateResumes(
  candidateId: string,
): Promise<ResumeListResponse> {
  const response = await api.get<ResumeListResponse>(
    `/api/v1/candidates/${candidateId}/resumes`,
  );

  return response.data;
}

export async function uploadCandidateResume(
  candidateId: string,
  file: File,
): Promise<ResumeUploadResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post<ResumeUploadResponse>(
    `/api/v1/candidates/${candidateId}/resume`,
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    },
  );

  return response.data;
}

export async function getCurrentResume(
  candidateId: string,
): Promise<Resume> {
  const response = await api.get<Resume>(
    `/api/v1/candidates/${candidateId}/resume`,
  );

  return response.data;
}

export async function downloadCandidateResume(
  candidateId: string,
  resumeId?: string,
): Promise<Blob> {
  const response = await api.get(
    `/api/v1/candidates/${candidateId}/resume/download`,
    {
      params: resumeId ? { resume_id: resumeId } : {},
      responseType: 'blob',
    },
  );

  return response.data;
}

export async function deleteCandidateResume(
  candidateId: string,
  resumeId: string,
): Promise<void> {
  await api.delete(
    `/api/v1/candidates/${candidateId}/resume/${resumeId}`,
  );
}