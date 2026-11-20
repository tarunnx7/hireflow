import { api } from '../../../services/api';

import type {
  Application,
  ApplicationListResponse,
  ApplicationFilters,
  ApplicationUpdate,
} from '../types/application';

export async function getApplications(
  filters: ApplicationFilters = {},
): Promise<ApplicationListResponse> {
  const response = await api.get<ApplicationListResponse>(
    '/api/v1/applications/',
    {
      params: filters,
    },
  );

  return response.data;
}

export async function getApplicationById(
  applicationId: string,
): Promise<Application> {
  const response = await api.get<Application>(
    `/api/v1/applications/${applicationId}`,
  );

  return response.data;
}

export async function updateApplication(
  applicationId: string,
  payload: ApplicationUpdate,
): Promise<Application> {
  const response = await api.patch<Application>(
    `/api/v1/applications/${applicationId}`,
    payload,
  );

  return response.data;
}