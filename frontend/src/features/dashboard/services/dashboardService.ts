import { api } from '../../../services/api';
import type { DashboardResponse } from '../types/dashboard';

export async function getDashboard(): Promise<DashboardResponse> {
  const { data } = await api.get<DashboardResponse>(
    '/api/analytics/dashboard',
  );

  return data;
}