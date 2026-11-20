import { useEffect, useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  BriefcaseBusiness,
  MapPin,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';

import { api } from '../../../services/api';
import './styles/careers.css';

interface JobDetails {
  id: string;
  title: string;
  description: string;
  location: string | null;
  employment_type: string;
  min_salary: number | null;
  max_salary: number | null;
  organization_name: string;
  organization_slug: string;
}

const formatEmploymentType = (value: string) =>
  value
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');

const formatSalary = (job: JobDetails) => {
  if (job.min_salary == null && job.max_salary == null) {
    return 'Not specified';
  }

  if (job.min_salary != null && job.max_salary != null) {
    return `${job.min_salary.toLocaleString()} - ${job.max_salary.toLocaleString()}`;
  }

  return (
    job.min_salary ?? job.max_salary
  )?.toLocaleString() ?? 'Not specified';
};

export default function JobDetailsPage() {
  const { jobId } = useParams<{
    organizationSlug?: string;
    jobId: string;
  }>();

  const [job, setJob] = useState<JobDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!jobId) {
      setError('Invalid job URL.');
      setLoading(false);
      return;
    }

    let cancelled = false;

    const fetchJob = async () => {
      try {
        setLoading(true);
        setError('');

        const response = await api.get<JobDetails>(
          `/api/v1/public/jobs/${jobId}`,
        );

        if (!cancelled) {
          setJob(response.data);
        }
      } catch (err) {
        console.error('Failed to fetch job details:', err);

        if (!cancelled) {
          setError(
            'Unable to find this job. It may no longer be available.',
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchJob();

    return () => {
      cancelled = true;
    };
  }, [jobId]);

  return (
    <main className="careers-page">
      <header className="careers-header">
        <Link to="/" className="careers-brand">
          <span className="careers-brand-icon">
            <BriefcaseBusiness size={19} />
          </span>
          <span>HireFlow</span>
        </Link>

        <span className="careers-header-label">Careers</span>
      </header>

      <div className="career-details-container">
        <Link
          to="/careers"
          className="career-back-link"
        >
          <ArrowLeft size={16} />
          Back to all jobs
        </Link>

        {loading ? (
          <div className="careers-empty-state">
            <p>Loading job details...</p>
          </div>
        ) : error || !job ? (
          <div className="careers-empty-state">
            <h3>Job unavailable</h3>
            <p>{error || 'This job could not be found.'}</p>

            <Link
              to="/careers"
              className="career-back-link"
            >
              Browse all jobs
            </Link>
          </div>
        ) : (
          <>
            <section className="career-details-header">
              <div className="career-company-mark">
                <BriefcaseBusiness size={25} />
              </div>

              <span className="careers-eyebrow">
                {job.organization_name}
              </span>

              <h1>{job.title}</h1>

              <div className="career-details-meta">
                <span>
                  <MapPin size={15} />
                  {job.location || 'Location not specified'}
                </span>

                <span>
                  <BriefcaseBusiness size={15} />
                  {formatEmploymentType(job.employment_type)}
                </span>
              </div>

              <div className="career-details-actions">
                <Link
                  to={`/careers/${job.organization_slug}/apply/${job.id}`}
                  className="career-apply-button"
                >
                  Apply for this position
                  <ArrowRight size={17} />
                </Link>
              </div>
            </section>

            <div className="career-details-layout">
              <article className="career-description">
                <section>
                  <h2>About this role</h2>
                  <p>{job.description}</p>
                </section>
              </article>

              <aside className="career-details-sidebar">
                <div className="career-overview">
                  <h3>Job overview</h3>

                  <div>
                    <span>Organization</span>
                    <strong>{job.organization_name}</strong>
                  </div>

                  <div>
                    <span>Employment type</span>
                    <strong>
                      {formatEmploymentType(job.employment_type)}
                    </strong>
                  </div>

                  <div>
                    <span>Location</span>
                    <strong>
                      {job.location || 'Not specified'}
                    </strong>
                  </div>

                  <div>
                    <span>Salary</span>
                    <strong>{formatSalary(job)}</strong>
                  </div>

                  <Link
                    to={`/careers/${job.organization_slug}/apply/${job.id}`}
                    className="career-sidebar-apply"
                  >
                    Apply now
                    <ArrowRight size={16} />
                  </Link>
                </div>
              </aside>
            </div>
          </>
        )}
      </div>

      <footer className="careers-footer">
        <span>Powered by HireFlow</span>
        <span>Thoughtful hiring starts here.</span>
      </footer>
    </main>
  );
}