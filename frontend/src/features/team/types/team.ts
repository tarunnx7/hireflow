export type TeamRole = 'ADMIN' | 'RECRUITER' | 'HIRING_MANAGER';

export interface TeamMember {
  id: string;
  full_name: string;
  email: string;
  role: TeamRole;
  is_active: boolean;
  created_at: string;
}

export interface InvitationCreate {
  email: string;
}

export interface InvitationResponse {
  id: string;
  email: string;
  role: string;
  expires_at: string;
  invitation_token: string | null;
}

export interface TeamMemberUpdate {
  is_active: boolean;
}