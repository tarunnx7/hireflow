import {
  Bell,
  Check,
  CheckCheck,
  Clock,
  RefreshCw,
  AlertCircle,
  Inbox,
} from 'lucide-react';

import { useNotifications } from '../hooks/useNotifications';

import type { Notification } from '../types/notification';

import './notifications.css';

function formatNotificationDate(date: string) {
  const notificationDate = new Date(date);

  if (Number.isNaN(notificationDate.getTime())) {
    return 'Unknown date';
  }

  return notificationDate.toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}

function getNotificationLabel(type: string) {
  return type
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function NotificationCard({
  notification,
  onMarkRead,
}: {
  notification: Notification;
  onMarkRead: (id: string) => void;
}) {
  return (
    <article
      className={`notification-card ${
        notification.is_read ? 'notification-read' : 'notification-unread'
      }`}
    >
      <div className="notification-card-icon">
        <Bell size={20} />
      </div>

      <div className="notification-card-content">
        <div className="notification-card-heading">
          <h3>{notification.title}</h3>

          {!notification.is_read && (
            <span className="notification-unread-badge">New</span>
          )}
        </div>

        <p>{notification.message}</p>

        <div className="notification-card-meta">
          <span className="notification-type">
            {getNotificationLabel(notification.notification_type)}
          </span>

          <span className="notification-date">
            <Clock size={13} />
            {formatNotificationDate(notification.created_at)}
          </span>
        </div>
      </div>

      {!notification.is_read && (
        <button
          type="button"
          className="notification-mark-read"
          onClick={() => onMarkRead(notification.id)}
          title="Mark as read"
          aria-label={`Mark ${notification.title} as read`}
        >
          <Check size={17} />
        </button>
      )}

      {notification.is_read && (
        <span className="notification-read-indicator">
          <CheckCheck size={17} />
        </span>
      )}
    </article>
  );
}

export default function NotificationsPage() {
  const {
    notifications,
    unreadCount,
    loading,
    error,
    refresh,
    markAsRead,
    markAllAsRead,
  } = useNotifications();

  const handleMarkAllRead = async () => {
    await markAllAsRead();
  };

  return (
    <div className="notifications-page">
      <div className="notifications-page-header">
        <div>
          <span className="notifications-eyebrow">
            WORKSPACE ACTIVITY
          </span>

          <h1>Notifications</h1>

          <p>
            Stay updated with important recruitment and workspace activities.
          </p>
        </div>

        <div className="notifications-header-actions">
          <button
            type="button"
            className="notification-refresh-button"
            onClick={() => void refresh()}
            disabled={loading}
          >
            <RefreshCw
              size={16}
              className={loading ? 'notification-spinning' : ''}
            />
            Refresh
          </button>

          <button
            type="button"
            className="notification-mark-all-button"
            onClick={() => void handleMarkAllRead()}
            disabled={loading || unreadCount === 0}
          >
            <CheckCheck size={16} />
            Mark all as read
          </button>
        </div>
      </div>

      <div className="notifications-summary">
        <div className="notification-summary-card">
          <div className="notification-summary-icon">
            <Bell size={20} />
          </div>

          <div>
            <span>Total notifications</span>
            <strong>{notifications.length}</strong>
          </div>
        </div>

        <div className="notification-summary-card">
          <div className="notification-summary-icon unread-summary-icon">
            <AlertCircle size={20} />
          </div>

          <div>
            <span>Unread notifications</span>
            <strong>{unreadCount}</strong>
          </div>
        </div>

        <div className="notification-summary-card">
          <div className="notification-summary-icon read-summary-icon">
            <CheckCheck size={20} />
          </div>

          <div>
            <span>Read notifications</span>
            <strong>{notifications.length - unreadCount}</strong>
          </div>
        </div>
      </div>

      <section className="notifications-list-section">
        <div className="notifications-list-header">
          <div>
            <h2>All notifications</h2>
            <span>
              {notifications.length} notification
              {notifications.length !== 1 ? 's' : ''}
            </span>
          </div>

          {unreadCount > 0 && (
            <span className="notifications-count-badge">
              {unreadCount} unread
            </span>
          )}
        </div>

        {error && (
          <div className="notifications-error" role="alert">
            <AlertCircle size={18} />
            <span>{error}</span>

            <button
              type="button"
              onClick={() => void refresh()}
            >
              Try again
            </button>
          </div>
        )}

        {loading && notifications.length === 0 ? (
          <div className="notifications-loading">
            <div className="loading-spinner" />
            <p>Loading notifications...</p>
          </div>
        ) : notifications.length === 0 && !error ? (
          <div className="notifications-empty">
            <div className="notifications-empty-icon">
              <Inbox size={32} />
            </div>

            <h3>You're all caught up!</h3>

            <p>
              There are no notifications to display right now.
              New activity will appear here.
            </p>
          </div>
        ) : (
          <div className="notifications-list">
            {notifications.map((notification) => (
              <NotificationCard
                key={notification.id}
                notification={notification}
                onMarkRead={(id) => void markAsRead(id)}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}