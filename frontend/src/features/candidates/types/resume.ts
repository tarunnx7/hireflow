export interface Resume {
  id: string;
  candidate_id: string;
  version: number;
  original_filename: string;
  content_type: string;
  file_extension: string;
  file_size: number;
  checksum_sha256: string;
  is_current: boolean;
  uploaded_at: string;
}

export interface ResumeListResponse {
  items: Resume[];
  total: number;
}

export interface ResumeUploadResponse {
  message: string;
  resume: Resume;
}

export interface ResumeDeleteResponse {
  message: string;
}