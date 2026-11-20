import { useState } from 'react';
import {
  Search,
  Plus,
  Users,
  Mail,
  MapPin,
  ChevronLeft,
  ChevronRight,
  RefreshCw,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { useCandidates } from '../hooks/useCandidates';

import '../styles/candidates.css';

export default function CandidatesPage() {
  const {
    candidates,
    total,
    page,
    totalPages,
    search,
    isLoading,
    error,
    setSearch,
    setPage,
    refresh,
  } = useCandidates();

  const [searchInput, setSearchInput] = useState(search);

  function handleSearch(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPage(1);
    setSearch(searchInput.trim());
  }

  return (
    <div className="candidates-page">
      <header className="page-header">
        <div>
          <span className="page-eyebrow">TALENT MANAGEMENT</span>
          <h1>Candidates</h1>
          <p>Manage and discover talent in your recruitment workspace.</p>
        </div>

        <Link to="/app/candidates/new" className="primary-button">
          <Plus size={17} />
          Add candidate
        </Link>
      </header>

      <div className="candidate-toolbar">
        <form onSubmit={handleSearch} className="candidate-search">
          <Search size={18} />
          <input
            type="search"
            placeholder="Search candidates by name or email..."
            value={searchInput}
            onChange={(event) => setSearchInput(event.target.value)}
          />
          <button type="submit">Search</button>
        </form>

        <div className="candidate-total">
          <Users size={17} />
          {total} candidates
        </div>
      </div>

      {error && (
        <div className="candidate-error" role="alert">
          {error}
          <button type="button" onClick={() => void refresh()}>
            <RefreshCw size={14} /> Retry
          </button>
        </div>
      )}

      <section className="candidate-list">
        {isLoading ? (
          <div className="candidate-empty">
            <div className="loading-spinner" />
            <p>Loading candidates...</p>
          </div>
        ) : candidates.length === 0 ? (
          <div className="candidate-empty">
            <Users size={34} />
            <h3>No candidates found</h3>
            <p>Add a candidate or try a different search.</p>
            <Link to="/app/candidates/new" className="primary-button">
              <Plus size={16} /> Add candidate
            </Link>
          </div>
        ) : (
          candidates.map((candidate) => (
            <Link
              to={`/app/candidates/${candidate.id}`}
              className="candidate-card"
              key={candidate.id}
            >
              <div className="candidate-avatar">
                {candidate.full_name.charAt(0).toUpperCase()}
              </div>

              <div className="candidate-information">
                <strong>{candidate.full_name}</strong>

                <span>
                  <Mail size={14} />
                  {candidate.email}
                </span>

                {candidate.location && (
                  <span>
                    <MapPin size={14} />
                    {candidate.location}
                  </span>
                )}
              </div>

              <span className="candidate-view">View profile →</span>
            </Link>
          ))
        )}
      </section>

      {!isLoading && totalPages > 1 && (
        <div className="candidate-pagination">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => setPage((current) => current - 1)}
          >
            <ChevronLeft size={16} /> Previous
          </button>

          <span>
            Page {page} of {totalPages}
          </span>

          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => setPage((current) => current + 1)}
          >
            Next <ChevronRight size={16} />
          </button>
        </div>
      )}
    </div>
  );
}