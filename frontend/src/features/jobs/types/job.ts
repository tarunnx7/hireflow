export type JobStatus = 'draft' | 'open' | 'closed' | 'archived';

export type EmploymentType =
  | 'full_time'
  | 'part_time'
  | 'contract'
  | 'internship';

export interface Job {
  id: string;
  organization_id: string;
  title: string;
  description: string;
  location: string | null;
  employment_type: EmploymentType;
  status: JobStatus;
  min_salary: number | null;
  max_salary: number | null;
  created_at: string;
  updated_at: string;
}

export interface CreateJobRequest {
  title: string;
  description: string;
  location?: string | null;
  employment_type: EmploymentType;
  status?: JobStatus;
  min_salary?: number | null;
  max_salary?: number | null;
}

export type UpdateJobRequest = Partial<CreateJobRequest>;

export interface JobListResponse {
  items: Job[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface JobFilters {
  page?: number;
  page_size?: number;
  status?: JobStatus;
  search?: string;
}