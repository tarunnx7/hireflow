import { useEffect, useMemo, useState } from 'react';
import {
  ArrowRight,
  BriefcaseBusiness,
  MapPin,
  Search,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';

import { api } from '../../../services/api';
import './styles/careers.css';

interface Job {
  id: string;
  title: string;
  description: string;
  location: string | null;
  employment_type: string;
  min_salary: number | null;
  max_salary: number | null;
  organization_name?: string;
  organization_slug?: string;
}

interface JobListResponse {
  items: Job[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

interface Organization {
  name: string;
  slug: string;
}

const formatEmploymentType = (value: string) =>
  value
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');

export default function CareersPage() {
  const { organizationSlug } = useParams<{
    organizationSlug: string;
  }>();

  const [jobs, setJobs] = useState<Job[]>([]);
  const [organization, setOrganization] =
    useState<Organization | null>(null);

  const [search, setSearch] = useState('');
  const [employmentType, setEmploymentType] = useState('All types');

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const isGlobalPortal = !organizationSlug;

  useEffect(() => {
    let cancelled = false;

    const fetchJobs = async () => {
      try {
        setLoading(true);
        setError('');

        const jobsEndpoint = organizationSlug
          ? `/api/v1/public/organizations/${organizationSlug}/jobs`
          : '/api/v1/public/jobs';

        const jobsResponse = await api.get<JobListResponse>(
          jobsEndpoint,
          {
            params: {
              page: 1,
              page_size: 100,
            },
          },
        );

        let organizationData: Organization | null = null;

        if (organizationSlug) {
          const organizationResponse = await api.get<Organization>(
            `/api/v1/public/organizations/${organizationSlug}`,
          );

          organizationData = organizationResponse.data;
        }

        if (cancelled) return;

        setJobs(jobsResponse.data.items);
        setOrganization(organizationData);
      } catch (err) {
        console.error('Failed to fetch careers data:', err);

        if (!cancelled) {
          setError('Unable to load job opportunities. Please try again.');
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchJobs();

    return () => {
      cancelled = true;
    };
  }, [organizationSlug]);

  const employmentTypes = [
    'All types',
    ...Array.from(
      new Set(
        jobs.map((job) =>
          formatEmploymentType(job.employment_type),
        ),
      ),
    ),
  ];

  const filteredJobs = useMemo(() => {
    const query = search.trim().toLowerCase();

    return jobs.filter((job) => {
      const searchableValues = [
        job.title,
        job.description,
        job.location ?? '',
        job.organization_name ?? '',
        job.employment_type,
      ];

      const matchesSearch =
        !query ||
        searchableValues.some((value) =>
          value.toLowerCase().includes(query),
        );

      const matchesEmploymentType =
        employmentType === 'All types' ||
        formatEmploymentType(job.employment_type) === employmentType;

      return matchesSearch && matchesEmploymentType;
    });
  }, [jobs, search, employmentType]);

  return (
    <main className="careers-page">
      <header className="careers-header">
        <Link to="/" className="careers-brand">
          <span className="careers-brand-icon">
            <BriefcaseBusiness size={19} />
          </span>
          <span>HireFlow</span>
        </Link>

        <span className="careers-header-label">
          {isGlobalPortal ? 'Job Portal' : 'Careers'}
        </span>
      </header>

      <section className="careers-hero">
        <div className="careers-hero-content">
          <span className="careers-eyebrow">
            {isGlobalPortal
              ? 'EXPLORE CAREER OPPORTUNITIES'
              : 'CAREER OPPORTUNITIES'}
          </span>

          <h1>
            Find work that
            <br />
            <span>moves you forward.</span>
          </h1>

          <p>
            {isGlobalPortal
              ? 'Discover opportunities from companies hiring on HireFlow. Find a role where your skills and ambitions can make a difference.'
              : `Explore opportunities at ${organization?.name ?? 'our company'}. Find a role where your skills and ambitions can make a difference.`}
          </p>
        </div>

        <div className="careers-search-panel">
          <div className="careers-search-field">
            <Search size={19} />

            <input
              type="search"
              placeholder="Search jobs, companies, locations or keywords"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              aria-label="Search jobs"
            />
          </div>

          <div className="careers-filter-field">
            <select
              value={employmentType}
              onChange={(event) =>
                setEmploymentType(event.target.value)
              }
              aria-label="Filter by employment type"
            >
              {employmentTypes.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <button
            type="button"
            className="careers-search-button"
            onClick={() =>
              document
                .getElementById('open-positions')
                ?.scrollIntoView({ behavior: 'smooth' })
            }
          >
            Search jobs
            <ArrowRight size={17} />
          </button>
        </div>
      </section>

      <section className="careers-openings" id="open-positions">
        <div className="careers-section-heading">
          <div>
            <span className="careers-eyebrow">
              {isGlobalPortal
                ? 'OPPORTUNITIES ACROSS COMPANIES'
                : 'EXPLORE OPPORTUNITIES'}
            </span>

            <h2>Open positions</h2>

            <p>
              {isGlobalPortal
                ? 'Explore published jobs from organizations on HireFlow.'
                : 'Find the role that matches your experience and interests.'}
            </p>
          </div>

          <span className="careers-job-count">
            {filteredJobs.length} positions
          </span>
        </div>

        {loading ? (
          <div className="careers-empty-state">
            <p>Loading job opportunities...</p>
          </div>
        ) : error ? (
          <div className="careers-empty-state">
            <h3>Something went wrong</h3>
            <p>{error}</p>
          </div>
        ) : filteredJobs.length > 0 ? (
          <div className="careers-job-list">
            {filteredJobs.map((job) => {
              const slug =
                job.organization_slug ?? organizationSlug;

              return (
                <article className="careers-job-item" key={job.id}>
                  <div className="careers-job-main">
                    <div className="careers-job-icon">
                      <BriefcaseBusiness size={21} />
                    </div>

                    <div className="careers-job-information">
                      <span className="careers-job-department">
                        {isGlobalPortal
                          ? job.organization_name
                          : formatEmploymentType(job.employment_type)}
                      </span>

                      <h3>{job.title}</h3>

                      <p>{job.description}</p>

                      <div className="careers-job-meta">
                        <span>
                          <MapPin size={14} />
                          {job.location || 'Location not specified'}
                        </span>

                        <span>
                          <BriefcaseBusiness size={14} />
                          {formatEmploymentType(job.employment_type)}
                        </span>
                      </div>
                    </div>
                  </div>

                  {slug && (
                    <Link
                      to={`/careers/${slug}/jobs/${job.id}`}
                      className="careers-job-link"
                      aria-label={`View ${job.title}`}
                    >
                      <ArrowRight size={19} />
                    </Link>
                  )}
                </article>
              );
            })}
          </div>
        ) : (
          <div className="careers-empty-state">
            <Search size={25} />

            <h3>No matching positions</h3>

            <p>
              {jobs.length === 0
                ? 'There are currently no published job openings.'
                : 'Try another keyword or employment type.'}
            </p>

            <button
              type="button"
              onClick={() => {
                setSearch('');
                setEmploymentType('All types');
              }}
            >
              Clear filters
            </button>
          </div>
        )}
      </section>

      <footer className="careers-footer">
        <span>Powered by HireFlow</span>
        <span>Thoughtful hiring starts here.</span>
      </footer>
    </main>
  );
}