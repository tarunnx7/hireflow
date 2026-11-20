import { useCallback, useEffect, useState } from 'react';
import {
  ArrowLeft,
  CalendarDays,
  Clock,
  Video,
  Save,
  MessageSquare,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';

import {
  getInterview,
  updateInterview,
} from '../services/interviewService';

import type {
  Interview,
  InterviewStatus,
} from '../types/interview';

import InterviewerAssignmentPanel from '../components/InterviewerAssignmentPanel';

import '../styles/interviews.css';

export default function InterviewDetailsPage() {
  const { interviewId } = useParams<{ interviewId: string }>();

  const [interview, setInterview] = useState<Interview | null>(null);
  const [status, setStatus] = useState<InterviewStatus>('SCHEDULED');
  const [feedback, setFeedback] = useState('');
  const [scheduledAt, setScheduledAt] = useState('');
  const [duration, setDuration] = useState(60);
  const [meetingUrl, setMeetingUrl] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadInterview = useCallback(async () => {
    if (!interviewId) return;

    setIsLoading(true);
    setError(null);

    try {
      const response = await getInterview(interviewId);

      setInterview(response);
      setStatus(response.status);
      setFeedback(response.feedback || '');
      setScheduledAt(
        new Date(response.scheduled_at).toISOString().slice(0, 16),
      );
      setDuration(response.duration_minutes);
      setMeetingUrl(response.meeting_url || '');
    } catch {
      setError('Unable to load interview.');
    } finally {
      setIsLoading(false);
    }
  }, [interviewId]);

  useEffect(() => {
    if (!interviewId) {
      setIsLoading(false);
      return;
    }

    let active = true;

    getInterview(interviewId)
      .then((response) => {
        if (!active) return;

        setInterview(response);
        setStatus(response.status);
        setFeedback(response.feedback || '');
        setScheduledAt(
          new Date(response.scheduled_at).toISOString().slice(0, 16),
        );
        setDuration(response.duration_minutes);
        setMeetingUrl(response.meeting_url || '');
      })
      .catch(() => {
        if (active) setError('Unable to load interview.');
      })
      .finally(() => {
        if (active) setIsLoading(false);
      });

    return () => {
      active = false;
    };
  }, [interviewId]);

  async function handleSave(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!interviewId) return;

    setIsSaving(true);
    setError(null);
    setSuccess(null);

    try {
      const updated = await updateInterview(interviewId, {
        status,
        feedback: feedback || null,
        scheduled_at: new Date(scheduledAt).toISOString(),
        duration_minutes: duration,
        meeting_url: meetingUrl || null,
      });

      setInterview(updated);
      setSuccess('Interview updated successfully.');
    } catch {
      setError(
        'Unable to update interview. Check the allowed status transition and feedback requirements.',
      );
    } finally {
      setIsSaving(false);
    }
  }

  if (isLoading) {
    return <div className="interview-empty">Loading interview...</div>;
  }

  if (!interview) {
    return (
      <div className="interview-error">
        {error || 'Interview not found.'}
        <button type="button" onClick={() => void loadInterview()}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="interview-details-page">
      <Link to="/app/interviews" className="interview-back-link">
        <ArrowLeft size={16} />
        Back to interviews
      </Link>

      <header className="page-header">
        <div>
          <span className="page-eyebrow">INTERVIEW DETAILS</span>
          <h1>{interview.type.replaceAll('_', ' ')} interview</h1>
          <p>
            Application #{interview.application_id.slice(0, 8)}
          </p>
        </div>
      </header>

      {error && (
        <div className="interview-error" role="alert">
          {error}
        </div>
      )}

      {success && (
        <div className="interview-success" role="status">
          {success}
        </div>
      )}

      <form className="interview-form" onSubmit={handleSave}>
        <div className="interview-summary">
          <div>
            <CalendarDays size={18} />
            <span>{new Date(interview.scheduled_at).toLocaleString()}</span>
          </div>

          <div>
            <Clock size={18} />
            <span>{interview.duration_minutes} minutes</span>
          </div>

          {interview.meeting_url && (
            <a
              href={interview.meeting_url}
              target="_blank"
              rel="noreferrer"
            >
              <Video size={18} />
              Join meeting
            </a>
          )}
        </div>

        <label>
          Interview status
          <select
            value={status}
            onChange={(event) =>
              setStatus(event.target.value as InterviewStatus)
            }
          >
            <option value="SCHEDULED">Scheduled</option>
            <option value="COMPLETED">Completed</option>
            <option value="CANCELLED">Cancelled</option>
          </select>
        </label>

        <label>
          Reschedule date and time
          <input
            type="datetime-local"
            required
            value={scheduledAt}
            onChange={(event) => setScheduledAt(event.target.value)}
          />
        </label>

        <label>
          Duration
          <select
            value={duration}
            onChange={(event) => setDuration(Number(event.target.value))}
          >
            <option value={15}>15 minutes</option>
            <option value={30}>30 minutes</option>
            <option value={45}>45 minutes</option>
            <option value={60}>60 minutes</option>
            <option value={90}>90 minutes</option>
            <option value={120}>120 minutes</option>
          </select>
        </label>

        <label>
          Meeting URL
          <input
            type="url"
            value={meetingUrl}
            onChange={(event) => setMeetingUrl(event.target.value)}
          />
        </label>

        <label>
          <span className="interview-label">
            <MessageSquare size={15} />
            Interview feedback
          </span>
          <textarea
            rows={6}
            value={feedback}
            onChange={(event) => setFeedback(event.target.value)}
            placeholder="Add interview feedback..."
          />
        </label>

        <div className="interview-form-actions">
          <button
            type="submit"
            className="primary-button"
            disabled={isSaving}
          >
            <Save size={16} />
            {isSaving ? 'Saving...' : 'Save changes'}
          </button>
        </div>
      </form>

      <InterviewerAssignmentPanel interviewId={interviewId!} />
    </div>
  );
}