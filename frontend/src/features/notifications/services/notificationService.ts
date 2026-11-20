import { api } from '../../../services/api';
import type { Notification, NotificationListResponse } from '../types/notification';

export async function getNotifications(
  page = 1,
  pageSize = 20,
): Promise<NotificationListResponse> {
  const response = await api.get<NotificationListResponse>(
    '/api/notifications/',
    {
      params: {
        page,
        page_size: pageSize,
      },
    },
  );

  return response.data;
}

export async function markNotificationRead(
  notificationId: string,
): Promise<Notification> {
  const response = await api.patch<Notification>(
    `/api/notifications/${notificationId}/read`,
  );

  return response.data;
}

export async function markAllNotificationsRead(): Promise<void> {
  await api.patch('/api/notifications/read-all');
}