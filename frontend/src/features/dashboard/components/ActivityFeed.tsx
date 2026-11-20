interface Activity {
  id: string;
  title: string;
  description: string;
  time: string;
  type: 'application' | 'interview' | 'job' | 'candidate';
}

const activities: Activity[] = [
  {
    id: '1',
    title: 'Activity feed is ready',
    description: 'Recruitment activities will appear here.',
    time: 'Just now',
    type: 'application',
  },
];

const activityIcons: Record<Activity['type'], string> = {
  application: '▧',
  interview: '◷',
  job: '▤',
  candidate: '♙',
};

export default function ActivityFeed() {
  return (
    <section className="dashboard-panel activity-panel">
      <div className="panel-header">
        <div>
          <h2>Recent Activity</h2>
          <p>Stay updated on your recruitment activity</p>
        </div>
      </div>

      <div className="activity-list">
        {activities.map((activity) => (
          <div className="activity-item" key={activity.id}>
            <div className={`activity-icon activity-${activity.type}`}>
              {activityIcons[activity.type]}
            </div>

            <div className="activity-content">
              <strong>{activity.title}</strong>
              <p>{activity.description}</p>
            </div>

            <span className="activity-time">{activity.time}</span>
          </div>
        ))}
      </div>
    </section>
  );
}