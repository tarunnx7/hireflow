import { api } from '../../../services/api';
import type {
  TeamMember,
  InvitationCreate,
  InvitationResponse,
  TeamMemberUpdate,
} from '../types/team';

export async function getTeamMembers(): Promise<TeamMember[]> {
  const response = await api.get<TeamMember[]>('/api/v1/team/');
  return response.data;
}

export async function inviteRecruiter(
  payload: InvitationCreate,
): Promise<InvitationResponse> {
  const response = await api.post<InvitationResponse>(
    '/api/v1/team/invitations',
    payload,
  );

  return response.data;
}

export async function updateTeamMember(
  memberId: string,
  payload: TeamMemberUpdate,
): Promise<TeamMember> {
  const response = await api.patch<TeamMember>(
    `/api/v1/team/${memberId}`,
    payload,
  );

  return response.data;
}