export interface Application {
  id: string;
  candidate_id: string;
  job_id: string;
  status: string;
  cover_letter: string | null;
  applied_at: string;
  updated_at: string;
}

export interface ApplicationListResponse {
  items: Application[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ApplicationFilters {
  page?: number;
  page_size?: number;
  job_id?: string;
  status?: string;
}

export interface ApplicationUpdate {
  status?: string;
  cover_letter?: string;
}