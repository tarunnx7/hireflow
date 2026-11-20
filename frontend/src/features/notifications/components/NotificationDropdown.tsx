import {
  Bell,
  CheckCheck,
  FileText,
  Calendar,
  Briefcase,
  Circle,
  X,
} from 'lucide-react';

import { useNotifications } from '../hooks/useNotifications';

interface Props {
  onClose: () => void;
}

function getNotificationIcon(type: string) {
  const normalized = type.toLowerCase();

  if (normalized.includes('interview')) {
    return <Calendar size={17} />;
  }

  if (normalized.includes('application')) {
    return <FileText size={17} />;
  }

  if (normalized.includes('job')) {
    return <Briefcase size={17} />;
  }

  return <Bell size={17} />;
}

export default function NotificationDropdown({ onClose }: Props) {
  const {
    notifications,
    unreadCount,
    loading,
    error,
    markAsRead,
    markAllAsRead,
  } = useNotifications();

  return (
    <div className="notification-dropdown">
      <div className="notification-dropdown-header">
        <div>
          <h3>Notifications</h3>
          <span>{unreadCount} unread</span>
        </div>

        <div className="notification-header-actions">
          {unreadCount > 0 && (
            <button
              type="button"
              onClick={() => void markAllAsRead()}
              title="Mark all as read"
            >
              <CheckCheck size={17} />
            </button>
          )}

          <button type="button" onClick={onClose} aria-label="Close">
            <X size={17} />
          </button>
        </div>
      </div>

      {loading && (
        <div className="notification-empty">Loading notifications...</div>
      )}

      {error && (
        <div className="notification-error">{error}</div>
      )}

      {!loading && !error && notifications.length === 0 && (
        <div className="notification-empty">
          <Bell size={25} />
          <p>You're all caught up!</p>
        </div>
      )}

      {!loading && notifications.length > 0 && (
        <div className="notification-list">
          {notifications.map((notification) => (
            <button
              type="button"
              key={notification.id}
              className={`notification-item ${
                notification.is_read ? '' : 'unread'
              }`}
              onClick={() => {
                if (!notification.is_read) {
                  void markAsRead(notification.id);
                }
              }}
            >
              <div className="notification-item-icon">
                {getNotificationIcon(notification.notification_type)}
              </div>

              <div className="notification-item-content">
                <strong>{notification.title}</strong>
                <p>{notification.message}</p>

                <span>
                  {new Date(notification.created_at).toLocaleString()}
                </span>
              </div>

              {!notification.is_read && (
                <Circle
                  size={9}
                  className="notification-unread-dot"
                  fill="currentColor"
                />
              )}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}