import { Link } from 'react-router-dom';

const actions = [
  {
    title: 'Create a job',
    description: 'Publish a new job opening',
    icon: '+',
    to: '/jobs',
  },
  {
    title: 'Add a candidate',
    description: 'Add a candidate to your talent pool',
    icon: '+',
    to: '/candidates',
  },
  {
    title: 'Review applications',
    description: 'Manage incoming applications',
    icon: '→',
    to: '/applications',
  },
];

export default function QuickActions() {
  return (
    <section className="dashboard-panel quick-actions-panel">
      <div className="panel-header">
        <div>
          <h2>Quick Actions</h2>
          <p>Common recruitment tasks</p>
        </div>
      </div>

      <div className="quick-actions-list">
        {actions.map((action) => (
          <Link
            className="quick-action"
            to={action.to}
            key={action.title}
          >
            <span className="quick-action-icon">{action.icon}</span>

            <span className="quick-action-content">
              <strong>{action.title}</strong>
              <small>{action.description}</small>
            </span>

            <span className="quick-action-arrow">→</span>
          </Link>
        ))}
      </div>
    </section>
  );
}