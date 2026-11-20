import { useCallback, useEffect, useState } from 'react';

import {
  getNotifications,
  markAllNotificationsRead,
  markNotificationRead,
} from '../services/notificationService';

import type { Notification } from '../types/notification';

export function useNotifications() {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchNotifications = useCallback(async () => {
    try {
      setError(null);

      const data = await getNotifications();

      setNotifications(data.items);
      setUnreadCount(data.unread_count);
    } catch {
      setError('Unable to load notifications.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchNotifications();

    const interval = window.setInterval(() => {
      void fetchNotifications();
    }, 30000);

    return () => window.clearInterval(interval);
  }, [fetchNotifications]);

  const markAsRead = async (id: string) => {
    try {
      const updated = await markNotificationRead(id);

      setNotifications((current) =>
        current.map((item) => item.id === id ? updated : item),
      );

      setUnreadCount((current) =>
        Math.max(0, current - 1),
      );
    } catch {
      setError('Unable to update notification.');
    }
  };

  const markAllAsRead = async () => {
    try {
      await markAllNotificationsRead();

      setNotifications((current) =>
        current.map((item) => ({
          ...item,
          is_read: true,
        })),
      );

      setUnreadCount(0);
    } catch {
      setError('Unable to update notifications.');
    }
  };

  return {
    notifications,
    unreadCount,
    loading,
    error,
    refresh: fetchNotifications,
    markAsRead,
    markAllAsRead,
  };
}