interface StatCardProps {
  title: string;
  value: string;
  description: string;
  icon: string;
}

export default function StatCard({
  title,
  value,
  description,
  icon,
}: StatCardProps) {
  return (
    <article className="stat-card">
      <div className="stat-card-header">
        <span className="stat-card-title">{title}</span>
        <span className="stat-card-icon">{icon}</span>
      </div>

      <div className="stat-card-value">{value}</div>
      <p className="stat-card-description">{description}</p>
    </article>
  );
}