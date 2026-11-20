export interface DashboardMetrics {
  total_jobs: number;
  open_jobs: number;
  total_candidates: number;
  total_applications: number;
  hired: number;
  rejected: number;
  hiring_rate: number;
  pipeline: Record<string, number>;
  total_interviews: number;
}

export interface DashboardResponse {
  metrics: DashboardMetrics;
  pipeline: Record<string, number>;
  interviews: number;
  top_jobs: Array<{
    job_id: string;
    title: string;
    applications: number;
    hired: number;
  }>;
}