import { useCallback, useEffect, useState } from 'react';

import {
  ClipboardList,
  Search,
  RefreshCw,
  Eye,
  X,
  CalendarDays,
  User,
  BriefcaseBusiness,
  FileText,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
} from 'lucide-react';

import {
  getApplications,
  updateApplication,
} from '../services/applicationService';

import type {
  Application,
  ApplicationListResponse,
} from '../types/application';

import '../styles/applications.css';

const PAGE_SIZE = 10;

function formatDate(date: string) {
  const parsed = new Date(date);

  if (Number.isNaN(parsed.getTime())) {
    return 'Unknown date';
  }

  return parsed.toLocaleDateString(undefined, {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}

function formatStatus(status: string) {
  return status
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function getStatusClass(status: string) {
  return status.toLowerCase().replace(/[^a-z0-9]+/g, '-');
}

export default function ApplicationsPage() {
  const [data, setData] = useState<ApplicationListResponse | null>(null);

  const [applications, setApplications] = useState<Application[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState('');

  const [selectedApplication, setSelectedApplication] =
    useState<Application | null>(null);

  const [updating, setUpdating] = useState(false);

  const fetchApplications = useCallback(async () => {
    try {
      setLoading(true);
      setError('');

      const response = await getApplications({
        page,
        page_size: PAGE_SIZE,
        ...(statusFilter ? { status: statusFilter } : {}),
      });

      setData(response);
      setApplications(response.items);
    } catch {
      setError('Unable to load applications. Please try again.');
    } finally {
      setLoading(false);
    }
  }, [page, statusFilter]);

  useEffect(() => {
    void fetchApplications();
  }, [fetchApplications]);

  const handleStatusUpdate = async (newStatus: string) => {
    if (!selectedApplication || !newStatus) return;

    try {
      setUpdating(true);
      setError('');

      const updated = await updateApplication(
        selectedApplication.id,
        {
          status: newStatus,
        },
      );

      setApplications((current) =>
        current.map((application) =>
          application.id === updated.id ? updated : application,
        ),
      );

      setSelectedApplication(updated);
    } catch {
      setError('Unable to update application status.');
    } finally {
      setUpdating(false);
    }
  };

  const totalApplications = data?.total ?? 0;
  const totalPages = data?.total_pages ?? 0;

  const uniqueStatuses = Array.from(
    new Set(applications.map((application) => application.status)),
  );

  return (
    <div className="applications-page">

      {/* Header */}
      <div className="applications-header">
        <div>
          <span className="applications-eyebrow">
            RECRUITMENT MANAGEMENT
          </span>

          <h1>Applications</h1>

          <p>
            Review and manage candidates who have applied for your jobs.
          </p>
        </div>

        <button
          type="button"
          className="applications-refresh-button"
          onClick={() => void fetchApplications()}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Summary */}
      <div className="applications-summary">
        <div className="application-summary-card">
          <div className="application-summary-icon">
            <ClipboardList size={21} />
          </div>

          <div>
            <span>Total applications</span>
            <strong>{totalApplications}</strong>
          </div>
        </div>

        <div className="application-summary-card">
          <div className="application-summary-icon">
            <CalendarDays size={21} />
          </div>

          <div>
            <span>Current page</span>
            <strong>{page} / {Math.max(totalPages, 1)}</strong>
          </div>
        </div>
      </div>

      {/* Applications list */}
      <section className="applications-section">

        <div className="applications-toolbar">
          <div>
            <h2>All applications</h2>
            <span>
              {totalApplications} application
              {totalApplications !== 1 ? 's' : ''}
            </span>
          </div>

          <div className="applications-filters">
            <div className="application-search">
              <Search size={16} />

              <span>Search is available through candidate details</span>
            </div>

            <select
              value={statusFilter}
              onChange={(event) => {
                setPage(1);
                setStatusFilter(event.target.value);
              }}
              aria-label="Filter by application status"
            >
              <option value="">All statuses</option>

              {uniqueStatuses.map((status) => (
                <option key={status} value={status}>
                  {formatStatus(status)}
                </option>
              ))}
            </select>
          </div>
        </div>

        {error && (
          <div className="applications-error" role="alert">
            <AlertCircle size={18} />
            {error}

            <button
              type="button"
              onClick={() => void fetchApplications()}
            >
              Retry
            </button>
          </div>
        )}

        {loading ? (
          <div className="applications-loading">
            <div className="loading-spinner" />
            <p>Loading applications...</p>
          </div>
        ) : applications.length === 0 && !error ? (
          <div className="applications-empty">
            <ClipboardList size={35} />

            <h3>No applications found</h3>

            <p>
              Applications submitted by candidates will appear here.
            </p>
          </div>
        ) : (
          <>
            <div className="applications-table-wrapper">
              <table className="applications-table">
                <thead>
                  <tr>
                    <th>Application</th>
                    <th>Candidate ID</th>
                    <th>Job ID</th>
                    <th>Applied on</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {applications.map((application) => (
                    <tr key={application.id}>
                      <td>
                        <span className="application-id">
                          #{application.id.slice(0, 8)}
                        </span>
                      </td>

                      <td>
                        <span className="application-reference">
                          {application.candidate_id.slice(0, 8)}
                        </span>
                      </td>

                      <td>
                        <span className="application-reference">
                          {application.job_id.slice(0, 8)}
                        </span>
                      </td>

                      <td>
                        {formatDate(application.applied_at)}
                      </td>

                      <td>
                        <span
                          className={`application-status status-${getStatusClass(
                            application.status,
                          )}`}
                        >
                          {formatStatus(application.status)}
                        </span>
                      </td>

                      <td>
                        <button
                          type="button"
                          className="application-view-button"
                          onClick={() =>
                            setSelectedApplication(application)
                          }
                        >
                          <Eye size={15} />
                          View
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div className="applications-pagination">
              <span>
                Page {page} of {Math.max(totalPages, 1)}
              </span>

              <div>
                <button
                  type="button"
                  disabled={page <= 1 || loading}
                  onClick={() => setPage((current) => current - 1)}
                >
                  <ChevronLeft size={17} />
                  Previous
                </button>

                <button
                  type="button"
                  disabled={page >= totalPages || loading}
                  onClick={() => setPage((current) => current + 1)}
                >
                  Next
                  <ChevronRight size={17} />
                </button>
              </div>
            </div>
          </>
        )}
      </section>

      {/* Application details */}
      {selectedApplication && (
        <div
          className="application-modal-overlay"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              setSelectedApplication(null);
            }
          }}
        >
          <section
            className="application-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="application-modal-title"
          >
            <div className="application-modal-header">
              <div>
                <span className="applications-eyebrow">
                  APPLICATION DETAILS
                </span>

                <h2 id="application-modal-title">
                  Application #{selectedApplication.id.slice(0, 8)}
                </h2>
              </div>

              <button
                type="button"
                onClick={() => setSelectedApplication(null)}
                aria-label="Close application details"
              >
                <X size={20} />
              </button>
            </div>

            <div className="application-detail-list">
              <div>
                <User size={18} />
                <span>Candidate ID</span>
                <strong>{selectedApplication.candidate_id}</strong>
              </div>

              <div>
                <BriefcaseBusiness size={18} />
                <span>Job ID</span>
                <strong>{selectedApplication.job_id}</strong>
              </div>

              <div>
                <CalendarDays size={18} />
                <span>Applied on</span>
                <strong>
                  {formatDate(selectedApplication.applied_at)}
                </strong>
              </div>
            </div>

            <div className="application-status-editor">
              <label htmlFor="application-status">
                Application status
              </label>

              <select
                id="application-status"
                value={selectedApplication.status}
                disabled={updating}
                onChange={(event) =>
                  void handleStatusUpdate(event.target.value)
                }
              >
                <option value={selectedApplication.status}>
                  {formatStatus(selectedApplication.status)}
                </option>

                {/* Other statuses are populated from the current page. */}
                {uniqueStatuses
                  .filter(
                    (status) => status !== selectedApplication.status,
                  )
                  .map((status) => (
                    <option key={status} value={status}>
                      {formatStatus(status)}
                    </option>
                  ))}
              </select>

              {updating && <span>Updating...</span>}
            </div>

            <div className="application-cover-letter">
              <div>
                <FileText size={18} />
                <h3>Cover letter</h3>
              </div>

              <p>
                {selectedApplication.cover_letter ||
                  'No cover letter provided.'}
              </p>
            </div>

            <div className="application-modal-footer">
              <button
                type="button"
                onClick={() => setSelectedApplication(null)}
              >
                Close
              </button>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}