export interface Candidate {
  id: string;
  organization_id: string;
  full_name: string;
  email: string;
  phone: string | null;
  resume_url: string | null;
  linkedin_url: string | null;
  location: string | null;
  summary: string | null;
  created_at: string;
  updated_at: string;
}

export interface CandidateCreate {
  full_name: string;
  email: string;
  phone?: string | null;
  linkedin_url?: string | null;
  location?: string | null;
  summary?: string | null;
}

export type CandidateUpdate = Partial<CandidateCreate>;

export interface CandidateListResponse {
  items: Candidate[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface CandidateFilters {
  page?: number;
  page_size?: number;
  search?: string;
}

export interface Resume {
  id: string;
  candidate_id: string;
  original_filename: string;
  content_type: string;
  file_size: number;
  is_current: boolean;
  uploaded_at: string;
}