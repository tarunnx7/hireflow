import { NavLink } from 'react-router-dom';
import type { ReactNode } from 'react';

interface NavigationItemProps {
  to: string;
  label: string;
  icon: ReactNode;
}

export default function NavigationItem({
  to,
  label,
  icon,
}: NavigationItemProps) {
  return (
    <NavLink
      to={to}
      end={to === '/app'}
      className={({ isActive }) =>
        `nav-item ${isActive ? 'active' : ''}`
      }
    >
      <span className="nav-icon">{icon}</span>
      <span className="nav-label">{label}</span>
    </NavLink>
  );
}