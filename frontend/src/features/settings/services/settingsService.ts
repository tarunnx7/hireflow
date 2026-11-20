import { api } from '../../../services/api';
import type {
  Organization,
  OrganizationUpdate,
  UserProfile,
} from '../types/settings';

export async function getOrganization(): Promise<Organization> {
  const response = await api.get<Organization>(
    '/api/v1/organizations/me',
  );

  return response.data;
}

export async function updateOrganization(
  payload: OrganizationUpdate,
): Promise<Organization> {
  const response = await api.patch<Organization>(
    '/api/v1/organizations/me',
    payload,
  );

  return response.data;
}

export async function getUserProfile(): Promise<UserProfile> {
  const response = await api.get<UserProfile>(
    '/api/v1/users/me',
  );

  return response.data;
}