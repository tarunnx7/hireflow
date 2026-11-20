import { useState } from 'react';
import { ArrowLeft, CalendarPlus } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

import { createInterview } from '../services/interviewService';

import type {
  InterviewCreate,
  InterviewType,
} from '../types/interview';

import '../styles/interviews.css';

export default function ScheduleInterviewPage() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    application_id: '',
    type: 'TECHNICAL' as InterviewType,
    scheduled_at: '',
    duration_minutes: 60,
    meeting_url: '',
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function updateField(
    field: keyof typeof form,
    value: string | number,
  ) {
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);

    const scheduledDate = new Date(form.scheduled_at);

    if (Number.isNaN(scheduledDate.getTime())) {
      setError('Please enter a valid interview date and time.');
      setIsSubmitting(false);
      return;
    }

    const payload: InterviewCreate = {
      application_id: form.application_id.trim(),
      type: form.type,
      scheduled_at: scheduledDate.toISOString(),
      duration_minutes: form.duration_minutes,
      meeting_url: form.meeting_url.trim() || null,
    };

    try {
      const interview = await createInterview(payload);
      navigate(`/app/interviews/${interview.id}`);
    } catch {
      setError(
        'Unable to schedule interview. Check the application ID and interview details.',
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="schedule-interview-page">
      <Link to="/app/interviews" className="interview-back-link">
        <ArrowLeft size={16} />
        Back to interviews
      </Link>

      <header className="page-header">
        <div>
          <span className="page-eyebrow">INTERVIEW MANAGEMENT</span>
          <h1>Schedule interview</h1>
          <p>Create an interview for an existing application.</p>
        </div>
      </header>

      <form className="interview-form" onSubmit={handleSubmit}>
        <div>
          <h2>Interview details</h2>
          <p>Provide the application and scheduling information.</p>
        </div>

        {error && (
          <div className="interview-error" role="alert">
            {error}
          </div>
        )}

        <label>
          Application ID *
          <input
            required
            value={form.application_id}
            onChange={(event) =>
              updateField('application_id', event.target.value)
            }
            placeholder="Paste application UUID"
          />
        </label>

        <label>
          Interview type *
          <select
            value={form.type}
            onChange={(event) =>
              updateField('type', event.target.value)
            }
          >
            <option value="TECHNICAL">Technical</option>
            <option value="HR">HR</option>
            <option value="PHONE">Phone</option>
            <option value="VIDEO">Video</option>
            <option value="IN_PERSON">In person</option>
          </select>
        </label>

        <label>
          Date and time *
          <input
            required
            type="datetime-local"
            value={form.scheduled_at}
            onChange={(event) =>
              updateField('scheduled_at', event.target.value)
            }
          />
        </label>

        <label>
          Duration *
          <select
            value={form.duration_minutes}
            onChange={(event) =>
              updateField('duration_minutes', Number(event.target.value))
            }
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
            value={form.meeting_url}
            onChange={(event) =>
              updateField('meeting_url', event.target.value)
            }
            placeholder="https://meet.example.com/..."
          />
        </label>

        <div className="interview-form-actions">
          <Link to="/app/interviews" className="secondary-button">
            Cancel
          </Link>

          <button
            type="submit"
            className="primary-button"
            disabled={isSubmitting}
          >
            <CalendarPlus size={16} />
            {isSubmitting ? 'Scheduling...' : 'Schedule interview'}
          </button>
        </div>
      </form>
    </div>
  );
}