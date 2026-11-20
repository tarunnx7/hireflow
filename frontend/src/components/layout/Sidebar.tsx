import {
  LayoutDashboard,
  BriefcaseBusiness,
  Users,
  ClipboardList,
  CalendarDays,
  Building2,
  Settings,
  Bell,
} from 'lucide-react';

import NavigationItem from './NavigationItem';

const navigationGroups = [
  {
    label: 'WORKSPACE',
    items: [
      { to: '/app', label: 'Overview', icon: LayoutDashboard },
      { to: '/app/jobs', label: 'Jobs', icon: BriefcaseBusiness },
      { to: '/app/candidates', label: 'Candidates', icon: Users },
      { to: '/app/applications', label: 'Applications', icon: ClipboardList },
      { to: '/app/interviews', label: 'Interviews', icon: CalendarDays },
      { to: '/app/notifications', label: 'Notifications', icon: Bell },
    ],
  },
  {
    label: 'ORGANIZATION',
    items: [
      { to: '/app/team', label: 'Team members', icon: Building2 },
      { to: '/app/settings', label: 'Settings', icon: Settings },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-logo">H</div>
        <span>hireflow</span>
      </div>

      <div className="organization-switcher">
        <div className="organization-avatar">H</div>

        <div className="organization-details">
          <strong>My Organization</strong>
          <span>Workspace</span>
        </div>
      </div>

      <nav className="sidebar-navigation">
        {navigationGroups.map((group) => (
          <div className="sidebar-group" key={group.label}>
            <p className="sidebar-label">{group.label}</p>

            {group.items.map((item) => (
              <NavigationItem
                key={item.to}
                to={item.to}
                label={item.label}
                icon={<item.icon size={18} strokeWidth={1.8} />}
              />
            ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="sidebar-footer-status">
          <span className="status-indicator" />
          All systems operational
        </div>

        <span className="sidebar-version">HireFlow · v1.0.0</span>
      </div>
    </aside>
  );
}