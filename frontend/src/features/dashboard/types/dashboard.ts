export interface PipelineMetric {
  status: string;
  count: number;
}

export interface DashboardResponse {
  total_jobs: number;
  open_jobs: number;
  total_candidates: number;
  total_applications: number;
  total_hired: number;
  total_rejected: number;
  hiring_rate: number;

  pipeline: PipelineMetric[];

  interviews: {
    total: number;
    scheduled: number;
    completed: number;
    cancelled: number;
  };

  top_jobs: Array<{
    job_id: string;
    job_title: string;
    total_applications: number;
    hired: number;
    rejected: number;
  }>;
}