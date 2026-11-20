export interface InterviewerAssignment {
  id: string;
  interview_id: string;
  user_id: string;
  assigned_at: string;
}

export interface InterviewerAssignmentCreate {
  user_ids: string[];
}