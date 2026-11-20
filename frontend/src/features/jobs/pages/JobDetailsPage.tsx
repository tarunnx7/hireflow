import { useCallback, useEffect, useState } from 'react';
import {
  ArrowLeft,
  BriefcaseBusiness,
  CalendarDays,
  MapPin,
  RefreshCw,
  Archive,
  XCircle,
  Send,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';

import {
  getJobById,
  publishJob,
  closeJob,
  archiveJob,
} from '../services/jobService';

import type { Job } from '../types/job';

import JobCandidateMatching from '../../ai-matching/components/JobCandidateMatching';

import './styles/jobDetails.css';

function formatSalary(value: number | null): string {
  if (value === null) return '';

  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(value);
}

function formatEmploymentType(value: string): string {
  return value
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function formatDate(value: string): string {
  return new Date(value).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}

export default function JobDetailsPage() {
  const { jobId } = useParams<{ jobId: string }>();

  const [job, setJob] = useState<Job | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isUpdating, setIsUpdating] = useState(false);
  const [error, setError] = useState('');
  const [actionError, setActionError] = useState('');

  const loadJob = useCallback(async () => {
    if (!jobId) {
      setError('Invalid job ID.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError('');

    try {
      const result = await getJobById(jobId);
      setJob(result);
    } catch {
      setError('Unable to load job details. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }, [jobId]);

  useEffect(() => {
    void loadJob();
  }, [loadJob]);

  async function handleAction(
    action: 'publish' | 'close' | 'archive',
  ) {
    if (!jobId || isUpdating) return;

    setIsUpdating(true);
    setActionError('');

    try {
      let updatedJob: Job;

      switch (action) {
        case 'publish':
          updatedJob = await publishJob(jobId);
          break;

        case 'close':
          updatedJob = await closeJob(jobId);
          break;

        case 'archive':
          updatedJob = await archiveJob(jobId);
          break;
      }

      setJob(updatedJob);
    } catch {
      setActionError(
        `Unable to ${action} this job. Please try again.`,
      );
    } finally {
      setIsUpdating(false);
    }
  }

  if (isLoading) {
    return (
      <div className="job-details-feedback">
        Loading job details...
      </div>
    );
  }

  if (error || !job) {
    return (
      <div className="job-details-feedback job-details-error">
        <p>{error || 'Job not found.'}</p>

        <button type="button" onClick={() => void loadJob()}>
          <RefreshCw size={15} />
          Try again
        </button>

        <Link to="/app/jobs">
          <ArrowLeft size={15} />
          Back to jobs
        </Link>
      </div>
    );
  }

  const salary =
    job.min_salary !== null || job.max_salary !== null
      ? [
          job.min_salary !== null
            ? formatSalary(job.min_salary)
            : null,
          job.max_salary !== null
            ? formatSalary(job.max_salary)
            : null,
        ]
            .filter(Boolean)
            .join(' – ')
      : 'Not specified';

  return (
    <div className="job-details-page">
      <Link to="/app/jobs" className="job-details-back">
        <ArrowLeft size={16} />
        Back to jobs
      </Link>

      <header className="job-details-header">
        <div className="job-details-heading">
          <div className="job-details-icon">
            <BriefcaseBusiness size={23} />
          </div>

          <div>
            <span className="dashboard-eyebrow">
              RECRUITMENT WORKSPACE
            </span>

            <h1>{job.title}</h1>

            <div className="job-details-meta">
              {job.location && (
                <span>
                  <MapPin size={14} />
                  {job.location}
                </span>
              )}

              <span>
                <BriefcaseBusiness size={14} />
                {formatEmploymentType(job.employment_type)}
              </span>

              <span>
                <CalendarDays size={14} />
                Created {formatDate(job.created_at)}
              </span>
            </div>
          </div>
        </div>

        <span
          className={`job-status-badge ${job.status.toLowerCase()}`}
        >
          {job.status.charAt(0).toUpperCase() + job.status.slice(1)}
        </span>
      </header>

      <section className="job-details-actions">
        {job.status === 'draft' && (
          <button
            type="button"
            className="job-action-primary"
            disabled={isUpdating}
            onClick={() => void handleAction('publish')}
          >
            <Send size={15} />
            {isUpdating ? 'Publishing...' : 'Publish job'}
          </button>
        )}

        {job.status === 'open' && (
          <button
            type="button"
            className="job-action-secondary"
            disabled={isUpdating}
            onClick={() => void handleAction('close')}
          >
            <XCircle size={15} />
            {isUpdating ? 'Closing...' : 'Close job'}
          </button>
        )}

        {job.status !== 'archived' && (
          <button
            type="button"
            className="job-action-danger"
            disabled={isUpdating}
            onClick={() => {
              if (window.confirm('Archive this job?')) {
                void handleAction('archive');
              }
            }}
          >
            <Archive size={15} />
            {isUpdating ? 'Archiving...' : 'Archive job'}
          </button>
        )}

        <button
          type="button"
          className="job-action-secondary"
          disabled={isUpdating}
          onClick={() => void loadJob()}
        >
          <RefreshCw size={15} />
          Refresh
        </button>
      </section>

      {actionError && (
        <div className="job-details-action-error" role="alert">
          {actionError}
        </div>
      )}

      <div className="job-details-content">
        <main className="job-details-main">
          <section className="job-details-card">
            <h2>Job description</h2>

            <div className="job-description-text">
              {job.description.split('\n').map((paragraph, index) =>
                paragraph.trim() ? (
                  <p key={index}>{paragraph}</p>
                ) : null,
              )}
            </div>
          </section>

          <section className="job-details-card">
            <h2>AI Candidate Matching</h2>

            <p className="job-details-section-description">
              Analyze candidate resumes against this job's
              requirements and discover the strongest matches.
            </p>

            <JobCandidateMatching
              jobId={job.id}
              jobTitle={job.title}
            />
          </section>
        </main>

        <aside className="job-details-sidebar">
          <section className="job-details-card">
            <h3>Job overview</h3>

            <div className="job-overview-item">
              <span>Status</span>
              <strong>{job.status.toUpperCase()}</strong>
            </div>

            <div className="job-overview-item">
              <span>Employment type</span>
              <strong>
                {formatEmploymentType(job.employment_type)}
              </strong>
            </div>

            <div className="job-overview-item">
              <span>Location</span>
              <strong>{job.location || 'Not specified'}</strong>
            </div>

            <div className="job-overview-item">
              <span>Salary range</span>
              <strong>{salary}</strong>
            </div>

            <div className="job-overview-item">
              <span>Created</span>
              <strong>{formatDate(job.created_at)}</strong>
            </div>

            <div className="job-overview-item">
              <span>Last updated</span>
              <strong>{formatDate(job.updated_at)}</strong>
            </div>
          </section>
        </aside>
      </div>
    </div>
  );
}