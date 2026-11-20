import { useState } from 'react';
import { ArrowLeft, Save } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

import { createCandidate } from '../services/candidateService';

import '../styles/candidates.css';

export default function CreateCandidatePage() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    location: '',
    linkedin_url: '',
    summary: '',
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function updateField(
    field: keyof typeof form,
    value: string,
  ) {
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      const candidate = await createCandidate({
        ...form,
        phone: form.phone || null,
        location: form.location || null,
        linkedin_url: form.linkedin_url || null,
        summary: form.summary || null,
      });

      navigate(`/app/candidates/${candidate.id}`);
    } catch {
      setError('Unable to create candidate. Check the details and try again.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="candidate-form-page">
      <Link to="/app/candidates" className="back-link">
        <ArrowLeft size={16} /> Back to candidates
      </Link>

      <header className="page-header">
        <div>
          <span className="page-eyebrow">TALENT MANAGEMENT</span>
          <h1>Add candidate</h1>
          <p>Create a candidate profile in your organization.</p>
        </div>
      </header>

      <form className="candidate-form" onSubmit={handleSubmit}>
        <div className="form-section-heading">
          <h2>Personal information</h2>
          <p>Enter the candidate's contact information.</p>
        </div>

        {error && <div className="candidate-error">{error}</div>}

        <label>
          Full name *
          <input
            required
            maxLength={255}
            value={form.full_name}
            onChange={(event) => updateField('full_name', event.target.value)}
            placeholder="Enter full name"
          />
        </label>

        <label>
          Email address *
          <input
            required
            type="email"
            value={form.email}
            onChange={(event) => updateField('email', event.target.value)}
            placeholder="candidate@example.com"
          />
        </label>

        <label>
          Phone number
          <input
            type="tel"
            value={form.phone}
            onChange={(event) => updateField('phone', event.target.value)}
            placeholder="+1 234 567 890"
          />
        </label>

        <label>
          Location
          <input
            value={form.location}
            onChange={(event) => updateField('location', event.target.value)}
            placeholder="City, Country"
          />
        </label>

        <label>
          LinkedIn profile
          <input
            type="url"
            value={form.linkedin_url}
            onChange={(event) =>
              updateField('linkedin_url', event.target.value)
            }
            placeholder="https://linkedin.com/in/..."
          />
        </label>

        <label>
          Professional summary
          <textarea
            rows={5}
            value={form.summary}
            onChange={(event) => updateField('summary', event.target.value)}
            placeholder="Brief candidate background..."
          />
        </label>

        <div className="candidate-form-actions">
          <Link to="/app/candidates" className="secondary-button">
            Cancel
          </Link>

          <button
            type="submit"
            className="primary-button"
            disabled={isSubmitting}
          >
            <Save size={16} />
            {isSubmitting ? 'Saving...' : 'Create candidate'}
          </button>
        </div>
      </form>
    </div>
  );
}