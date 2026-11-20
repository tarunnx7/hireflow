import { useCallback, useEffect, useState } from 'react';
import {
  ArrowLeft,
  Mail,
  Phone,
  MapPin,
  ExternalLink,
  RefreshCw,
} from 'lucide-react';

import { Link, useParams } from 'react-router-dom';

import ResumeManager from '../components/ResumeManager';

import {
  getCandidate,
} from '../services/candidateService';

import type { Candidate } from '../types/candidate';

import '../styles/candidates.css';
import '../styles/resume.css';

export default function CandidateDetailsPage() {
  const { candidateId } = useParams<{ candidateId: string }>();

  const [candidate, setCandidate] = useState<Candidate | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadCandidate = useCallback(async () => {
    if (!candidateId) return;

    setIsLoading(true);
    setError(null);

    try {
      const candidateData = await getCandidate(candidateId);
      setCandidate(candidateData);
    } catch {
      setError('Unable to load candidate profile.');
    } finally {
      setIsLoading(false);
    }
  }, [candidateId]);

  useEffect(() => {
    void loadCandidate();
  }, [loadCandidate]);

  if (!candidateId) {
    return (
      <div className="candidate-error">
        Candidate ID is missing.
        <Link to="/app/candidates">Back to candidates</Link>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="candidate-loading">
        Loading candidate...
      </div>
    );
  }

  if (error && !candidate) {
    return (
      <div className="candidate-error" role="alert">
        {error}
        <button type="button" onClick={() => void loadCandidate()}>
          <RefreshCw size={14} />
          Retry
        </button>
      </div>
    );
  }

  if (!candidate) return null;

  return (
    <div className="candidate-details-page">

      <Link to="/app/candidates" className="back-link">
        <ArrowLeft size={16} />
        Back to candidates
      </Link>

      {error && (
        <div className="candidate-error" role="alert">
          {error}
        </div>
      )}

      <section className="candidate-profile-header">
        <div className="candidate-profile-avatar">
          {candidate.full_name.charAt(0).toUpperCase()}
        </div>

        <div>
          <span className="page-eyebrow">
            CANDIDATE PROFILE
          </span>

          <h1>{candidate.full_name}</h1>

          <p>
            {candidate.summary || 'No professional summary provided.'}
          </p>
        </div>
      </section>

      <div className="candidate-details-grid">

        <section className="candidate-detail-card">
          <h2>Contact information</h2>

          <div className="candidate-detail-row">
            <Mail size={17} />
            <span>{candidate.email}</span>
          </div>

          {candidate.phone && (
            <div className="candidate-detail-row">
              <Phone size={17} />
              <span>{candidate.phone}</span>
            </div>
          )}

          {candidate.location && (
            <div className="candidate-detail-row">
              <MapPin size={17} />
              <span>{candidate.location}</span>
            </div>
          )}

          {candidate.linkedin_url && (
            <a
              href={candidate.linkedin_url}
              target="_blank"
              rel="noreferrer"
              className="candidate-detail-row"
            >
              <ExternalLink size={17} />
              <span>LinkedIn profile</span>
            </a>
          )}
        </section>

      </div>

      {/* Resume Management */}
      <ResumeManager candidateId={candidateId} />

    </div>
  );
}