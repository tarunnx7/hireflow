import { useMemo, useState } from 'react';
import {
  BriefcaseBusiness,
  Plus,
  Search,
  ChevronLeft,
  ChevronRight,
  MapPin,
  MoreHorizontal,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { useJobs } from '../hooks/useJobs';
import type { JobStatus } from '../types/job';

const statusLabels: Record<JobStatus, string> = {
  draft: 'Draft',
  open: 'Open',
  closed: 'Closed',
  archived: 'Archived',
};

export default function JobsPage() {
  const {
    jobs,
    pagination,
    isLoading,
    error,
    setFilters,
    refresh,
  } = useJobs();

  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<JobStatus | 'all'>('all');

  const filteredJobs = useMemo(() => {
    const query = search.trim().toLowerCase();

    return jobs.filter((job) => {
      const matchesSearch =
        !query ||
        job.title.toLowerCase().includes(query) ||
        job.location?.toLowerCase().includes(query);

      const matchesStatus =
        statusFilter === 'all' || job.status === statusFilter;

      return matchesSearch && matchesStatus;
    });
  }, [jobs, search, statusFilter]);

  function changePage(page: number) {
    setFilters({ page });
  }

  return (
    <div className="jobs-page">
      <header className="jobs-header">
        <div>
          <span className="dashboard-eyebrow">RECRUITMENT WORKSPACE</span>
          <h1>Jobs</h1>
          <p>Manage your organization's job openings and hiring activity.</p>
        </div>

        <Link to="/jobs/new" className="dashboard-primary-action">
          <Plus size={17} />
          Create job
        </Link>
      </header>

      <section className="jobs-toolbar">
        <div className="jobs-search">
          <Search size={17} />
          <input
            type="search"
            placeholder="Search job title or location..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            aria-label="Search jobs"
          />
        </div>

        <select
          className="jobs-status-filter"
          value={statusFilter}
          onChange={(event) =>
            setStatusFilter(event.target.value as JobStatus | 'all')
          }
          aria-label="Filter jobs by status"
        >
          <option value="all">All statuses</option>
          <option value="open">Open</option>
          <option value="draft">Draft</option>
          <option value="closed">Closed</option>
          <option value="archived">Archived</option>
        </select>
      </section>

      <section className="jobs-table-section">
        <div className="jobs-table-heading">
          <div>
            <h2>All positions</h2>
            <p>
              {pagination
                ? `${pagination.total} positions`
                : 'Job listings of your organisation'}
            </p>
          </div>
        </div>

        {isLoading ? (
          <div className="jobs-feedback">Loading jobs...</div>
        ) : error ? (
          <div className="jobs-feedback jobs-error">
            <p>{error}</p>
            <button type="button" onClick={() => void refresh()}>
              Try again
            </button>
          </div>
        ) : filteredJobs.length === 0 ? (
          <div className="jobs-empty-state">
            <div className="empty-state-icon">
              <BriefcaseBusiness size={22} />
            </div>
            <strong>
              {search || statusFilter !== 'all'
                ? 'No matching jobs'
                : 'No jobs created yet'}
            </strong>
            <p>
              {search || statusFilter !== 'all'
                ? 'Try changing your search or status filter.'
                : 'Create your first job opening to start attracting candidates.'}
            </p>
            {!search && statusFilter === 'all' && (
              <Link to="/jobs/new" className="empty-state-action">
                <Plus size={15} />
                Create your first job
              </Link>
            )}
          </div>
        ) : (
          <>
            <div className="jobs-table-wrapper">
              <table className="jobs-table">
                <thead>
                  <tr>
                    <th>Position</th>
                    <th>Employment type</th>
                    <th>Status</th>
                    <th>Created</th>
                    <th aria-label="Actions" />
                  </tr>
                </thead>

                <tbody>
                  {filteredJobs.map((job) => (
                    <tr key={job.id}>
                      <td>
                        <div className="job-title-cell">
                          <strong>{job.title}</strong>
                          {job.location && (
                            <span>
                              <MapPin size={12} />
                              {job.location}
                            </span>
                          )}
                        </div>
                      </td>

                      <td>
                        {job.employment_type.replaceAll('_', ' ').toLowerCase()}
                      </td>

                      <td>
                        <span
                          className={`job-status-badge ${job.status.toLowerCase()}`}
                        >
                          {statusLabels[job.status]}
                        </span>
                      </td>

                      <td>
                        {new Date(job.created_at).toLocaleDateString()}
                      </td>

                      <td>
                        <Link
                          to={`/app/jobs/${job.id}`}
                          className="job-row-action"
                          aria-label={`View ${job.title}`}
                        >
                          <MoreHorizontal size={18} />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {pagination && pagination.total_pages > 1 && (
              <div className="jobs-pagination">
                <span>
                  Page {pagination.page} of {pagination.total_pages}
                </span>

                <div>
                  <button
                    type="button"
                    disabled={pagination.page <= 1}
                    onClick={() => changePage(pagination.page - 1)}
                    aria-label="Previous page"
                  >
                    <ChevronLeft size={17} />
                  </button>

                  <button
                    type="button"
                    disabled={pagination.page >= pagination.total_pages}
                    onClick={() => changePage(pagination.page + 1)}
                    aria-label="Next page"
                  >
                    <ChevronRight size={17} />
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </section>
    </div>
  );
}