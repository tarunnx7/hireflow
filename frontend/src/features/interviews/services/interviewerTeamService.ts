import { api } from '../../../services/api';

export interface TeamMember {
  id: string;
  full_name: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export async function getTeamMembers(): Promise<TeamMember[]> {
  const response = await api.get<TeamMember[]>('/api/v1/team/');

  return response.data;
}