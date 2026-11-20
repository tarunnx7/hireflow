export type InterviewType =
  | 'PHONE'
  | 'VIDEO'
  | 'IN_PERSON'
  | 'TECHNICAL'
  | 'HR';

export type InterviewStatus =
  | 'SCHEDULED'
  | 'COMPLETED'
  | 'CANCELLED';

export interface Interview {
  id: string;
  application_id: string;
  type: InterviewType;
  status: InterviewStatus;
  scheduled_at: string;
  duration_minutes: number;
  meeting_url: string | null;
  feedback: string | null;
  created_at: string;
}

export interface InterviewCreate {
  application_id: string;
  type: InterviewType;
  scheduled_at: string;
  duration_minutes: number;
  meeting_url?: string | null;
}

export interface InterviewUpdate {
  scheduled_at?: string;
  duration_minutes?: number;
  meeting_url?: string | null;
  status?: InterviewStatus;
  feedback?: string | null;
}

export interface InterviewFilters {
  page?: number;
  page_size?: number;
  status?: InterviewStatus;
}

export interface InterviewListResponse {
  items: Interview[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}