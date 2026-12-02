import { useState } from 'react';
import {
  Search,
  Bell,
  ChevronDown,
  LogOut,
  Command,
} from 'lucide-react';

import { useAuth } from '../../features/auth/context/useAuth';
import NotificationDropdown from '../../features/notifications/components/NotificationDropdown';
import { useNotifications } from '../../features/notifications/hooks/useNotifications';

export default function Topbar() {
  const { user, logout } = useAuth();

  const [showNotifications, setShowNotifications] = useState(false);

  const { unreadCount } = useNotifications();

  const initials =
    user?.full_name
      ?.split(' ')
      .map((part) => part[0])
      .join('')
      .slice(0, 2)
      .toUpperCase() || 'U';

  return (
    <header className="topbar">
      <div className="topbar-search">
        <Search size={17} />

        <input
          type="search"
          placeholder="Search anything..."
          aria-label="Search"
        />

        <span className="search-shortcut">
          <Command size={12} /> K
        </span>
      </div>

      <div className="topbar-actions">
        <div className="notification-wrapper">
          <button
            type="button"
            className="notification-button"
            aria-label="Notifications"
            aria-expanded={showNotifications}
            onClick={() => setShowNotifications((current) => !current)}
          >
            <Bell size={19} />

            {unreadCount > 0 && (
              <span className="notification-badge">
                {unreadCount > 99 ? '99+' : unreadCount}
              </span>
            )}
          </button>

          {showNotifications && (
            <NotificationDropdown
              onClose={() => setShowNotifications(false)}
            />
          )}
        </div>

        <div className="topbar-divider" />

        <div className="profile-section">
          <div className="user-avatar">{initials}</div>

          <div className="user-details">
            <strong>{user?.full_name || 'User'}</strong>
            <span>{user?.role === 'admin' ? 'Admin' : 'Member'}</span>
          </div>

          <button
            type="button"
            className="profile-menu-button"
            onClick={logout}
            aria-label="Log out"
            title="Log out"
          >
            <LogOut size={17} />
          </button>

          <ChevronDown size={14} className="profile-chevron" />
        </div>
      </div>
    </header>
  );
}