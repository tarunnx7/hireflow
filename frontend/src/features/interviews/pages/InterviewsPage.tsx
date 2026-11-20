import {
  CalendarDays,
  Clock,
  ChevronLeft,
  ChevronRight,
  Plus,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { useInterviews } from '../hooks/useInterviews';

import type {
  InterviewStatus,
} from '../types/interview';

import '../styles/interviews.css';

const statuses: InterviewStatus[] = [
  'SCHEDULED',
  'COMPLETED',
  'CANCELLED',
];

function formatDate(value: string) {
  return new Date(value).toLocaleString(undefined, {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

export default function InterviewsPage() {
  const {
    interviews,
    total,
    page,
    totalPages,
    status,
    isLoading,
    error,
    setPage,
    setStatus,
  } = useInterviews();

  return (
    <div className="interviews-page">
      <header className="page-header">
        <div>
          <span className="page-eyebrow">RECRUITMENT WORKSPACE</span>
          <h1>Interviews</h1>
          <p>Schedule and manage candidate interviews.</p>
        </div>

        <Link
          to="/app/interviews/new"
          className="primary-button"
        >
          <Plus size={17} />
          Schedule interview
        </Link>
      </header>

      <section className="interview-toolbar">
        <div className="interview-total">
          <CalendarDays size={18} />
          {total} interviews
        </div>

        <select
          value={status}
          aria-label="Filter interviews by status"
          onChange={(event) => {
            setPage(1);
            setStatus(event.target.value as InterviewStatus | '');
          }}
        >
          <option value="">All statuses</option>
          {statuses.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
      </section>

      {error && (
        <div className="interview-error" role="alert">
          {error}
        </div>
      )}

      <section className="interview-list">
        {isLoading ? (
          <div className="interview-empty">
            Loading interviews...
          </div>
        ) : interviews.length === 0 ? (
          <div className="interview-empty">
            <CalendarDays size={35} />
            <h3>No interviews found</h3>
            <p>Scheduled interviews will appear here.</p>
            <Link
              to="/app/interviews/new"
              className="primary-button"
            >
              <Plus size={16} />
              Schedule interview
            </Link>
          </div>
        ) : (
          interviews.map((interview) => (
            <Link
              to={`/app/interviews/${interview.id}`}
              className="interview-card"
              key={interview.id}
            >
              <div className="interview-icon">
                <CalendarDays size={21} />
              </div>

              <div className="interview-information">
                <strong>
                  {interview.type.replaceAll('_', ' ')} Interview
                </strong>

                <span>
                  Application: {interview.application_id.slice(0, 8)}
                </span>

                <span>
                  <Clock size={14} />
                  {formatDate(interview.scheduled_at)}
                </span>
              </div>

              <div className="interview-card-meta">
                <span className={`interview-status status-${interview.status.toLowerCase()}`}>
                  {interview.status}
                </span>

                <span className="interview-duration">
                  {interview.duration_minutes} minutes
                </span>
              </div>
            </Link>
          ))
        )}
      </section>

      {!isLoading && totalPages > 1 && (
        <div className="interview-pagination">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => setPage((current) => current - 1)}
          >
            <ChevronLeft size={16} />
            Previous
          </button>

          <span>
            Page {page} of {totalPages}
          </span>

          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => setPage((current) => current + 1)}
          >
            Next
            <ChevronRight size={16} />
          </button>
        </div>
      )}
    </div>
  );
}