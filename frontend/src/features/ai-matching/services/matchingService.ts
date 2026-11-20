import { api } from "../../../services/api";
import type { JobMatchResponse } from "../types/matching";

export const matchCandidatesToJob = async (
  jobId: string,
  topK = 20,
): Promise<JobMatchResponse> => {
  const response = await api.post<JobMatchResponse>(
    `/api/ai/jobs/${jobId}/match`,
    {
      top_k: topK,
    },
  );

  return response.data;
};