import { useCallback, useEffect, useState } from 'react';
import {
  ArrowUpRight,
  BriefcaseBusiness,
  Users,
  ClipboardList,
  CalendarDays,
  Plus,
  ChevronRight,
  Clock3,
  RefreshCw,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { getDashboard } from '../services/dashboardService';
import type { DashboardResponse } from '../types/dashboard';

const metrics = [
  { label: 'Open positions', key: 'open_jobs', icon: BriefcaseBusiness, path: '/app/jobs' },
  { label: 'Total candidates', key: 'total_candidates', icon: Users, path: '/app/candidates' },
  { label: 'Applications', key: 'total_applications', icon: ClipboardList, path: '/app/applications' },
  { label: 'Upcoming interviews', key: 'total_interviews', icon: CalendarDays, path: '/app/interviews' },
] as const;

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDashboard = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await getDashboard();
      setDashboard(response);
    } catch {
      setError('Unable to load dashboard data. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    getDashboard()
      .then((response) => {
        if (active) {
          setDashboard(response);
          setError(null);
        }
      })
      .catch(() => {
        if (active) {
          setError('Unable to load dashboard data. Please try again.');
        }
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const metricValues = dashboard?.metrics;

  return (
    <div className="dashboard-page">
      <header className="dashboard-header">
        <div>
          <span className="dashboard-eyebrow">WORKSPACE OVERVIEW</span>
          <h1>Good to see you.</h1>
          <p>Here's an overview of your recruitment workspace.</p>
        </div>

        <Link to="/app/jobs/new" className="dashboard-primary-action">
          <Plus size={17} />
          Create a job
        </Link>
      </header>

      {error && (
        <div className="dashboard-error" role="alert">
          <span>{error}</span>
          <button type="button" onClick={() => void loadDashboard()}>
            <RefreshCw size={14} /> Retry
          </button>
        </div>
      )}

      <section className="dashboard-metrics" aria-label="Recruitment overview">
        {metrics.map(({ label, key, icon: Icon, path }) => (
          <Link to={path} className="dashboard-metric" key={key}>
            <div className="metric-icon">
              <Icon size={18} strokeWidth={1.8} />
            </div>
            <div className="metric-information">
              <span>{label}</span>
              <strong>
                {isLoading ? '—' : (metricValues?.[key] ?? 0).toLocaleString()}
              </strong>
            </div>
            <ArrowUpRight size={16} className="metric-link-icon" />
          </Link>
        ))}
      </section>

      <div className="dashboard-content-grid">
        <section className="dashboard-section applications-section">
          <div className="section-heading">
            <div>
              <h2>Recruitment pipeline</h2>
              <p>Overview of your application stages.</p>
            </div>
            <Link to="/app/applications" className="section-link">
              View all <ChevronRight size={15} />
            </Link>
          </div>

          {isLoading ? (
            <div className="dashboard-empty-state">
              <p>Loading pipeline...</p>
            </div>
          ) : (
            <div className="dashboard-pipeline">
              {Object.entries(
                dashboard?.pipeline ?? metricValues?.pipeline ?? {},
              ).map(([stage, count]) => (
                <div className="dashboard-pipeline-row" key={stage}>
                  <span>{stage.replaceAll('_', ' ')}</span>
                  <strong>{count}</strong>
                </div>
              ))}

              {Object.keys(
                dashboard?.pipeline ?? metricValues?.pipeline ?? {},
              ).length === 0 && (
                <div className="dashboard-empty-state">
                  <ClipboardList size={22} />
                  <strong>No applications yet</strong>
                  <p>Applications will appear here as candidates apply.</p>
                </div>
              )}
            </div>
          )}
        </section>

        <section className="dashboard-section interviews-section">
          <div className="section-heading">
            <div>
              <h2>Hiring summary</h2>
              <p>Your recruitment performance.</p>
            </div>
          </div>

          <div className="dashboard-summary">
            <div>
              <span>Successfully hired</span>
              <strong>{isLoading ? '—' : metricValues?.hired ?? 0}</strong>
            </div>
            <div>
              <span>Rejected applications</span>
              <strong>{isLoading ? '—' : metricValues?.rejected ?? 0}</strong>
            </div>
            <div>
              <span>Hiring rate</span>
              <strong>
                {isLoading
                  ? '—'
                  : `${Number(metricValues?.hiring_rate ?? 0).toFixed(1)}%`}
              </strong>
            </div>
          </div>

          <Link to="/app/interviews" className="dashboard-interview-link">
            <Clock3 size={16} />
            Manage interviews
            <ArrowUpRight size={15} />
          </Link>
        </section>
      </div>

      <section className="dashboard-section jobs-overview">
        <div className="section-heading">
          <div>
            <h2>Top performing jobs</h2>
            <p>Positions attracting candidate applications.</p>
          </div>
          <Link to="/app/jobs" className="section-link">
            Manage jobs <ChevronRight size={15} />
          </Link>
        </div>

        {isLoading ? (
          <div className="dashboard-empty-state compact">
            <p>Loading job performance...</p>
          </div>
        ) : !dashboard?.top_jobs?.length ? (
          <div className="dashboard-empty-state compact">
            <BriefcaseBusiness size={22} />
            <strong>No job performance data yet</strong>
            <p>Create and publish a job to start recruiting.</p>
            <Link to="/app/jobs/new" className="empty-state-action">
              Create a job <ArrowUpRight size={15} />
            </Link>
          </div>
        ) : (
          <div className="dashboard-top-jobs">
            {dashboard.top_jobs.map((job) => (
              <div className="dashboard-top-job" key={job.job_id}>
                <div>
                  <strong>{job.title}</strong>
                  <span>{job.applications} applications</span>
                </div>
                <span>{job.hired} hired</span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}