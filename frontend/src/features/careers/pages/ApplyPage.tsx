import {
  useRef,
  useState,
  type ChangeEvent,
  type FormEvent,
} from 'react';

import {
  ArrowLeft,
  BriefcaseBusiness,
  CheckCircle2,
  FileText,
  Upload,
  X,
} from 'lucide-react';

import { Link, useParams } from 'react-router-dom';
import axios from 'axios';

import { api } from '../../../services/api';

import './styles/careers.css';

const MAX_FILE_SIZE = 5 * 1024 * 1024;
const ALLOWED_FILE_TYPES = ['application/pdf'];

export default function ApplyPage() {
  const { organizationSlug, jobId } = useParams<{
    organizationSlug: string;
    jobId: string;
  }>();

  const fileInputRef = useRef<HTMLInputElement>(null);

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [linkedinUrl, setLinkedinUrl] = useState('');
  const [coverLetter, setCoverLetter] = useState('');
  const [resume, setResume] = useState<File | null>(null);

  const [error, setError] = useState('');
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const organizationName = organizationSlug
    ? organizationSlug
        .split('-')
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ')
    : 'Company';

  function handleResumeChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!ALLOWED_FILE_TYPES.includes(file.type)) {
      setError('Please upload your resume in PDF format.');
      event.target.value = '';
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setError('Resume must be smaller than 5 MB.');
      event.target.value = '';
      return;
    }

    setError('');
    setResume(file);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');

    if (!organizationSlug || !jobId) {
      setError('Invalid application link. Please return to the careers page.');
      return;
    }

    if (!resume) {
      setError('Please upload your resume before submitting.');
      return;
    }

    if (isSubmitting) return;

    const formData = new FormData();

    formData.append('full_name', fullName.trim());
    formData.append('email', email.trim());
    formData.append('resume', resume);

    if (phone.trim()) {
      formData.append('phone', phone.trim());
    }

    if (linkedinUrl.trim()) {
      formData.append('linkedin_url', linkedinUrl.trim());
    }

    if (coverLetter.trim()) {
      formData.append('cover_letter', coverLetter.trim());
    }

    try {
      setIsSubmitting(true);

      await api.post(
        `/api/v1/public/organizations/${encodeURIComponent(
          organizationSlug,
        )}/jobs/${jobId}/applications`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        },
      );

      setIsSubmitted(true);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        const status = err.response?.status;
        const detail = err.response?.data?.detail;

        if (status === 409) {
          setError(
            typeof detail === 'string'
              ? detail
              : 'You have already applied for this position.',
          );
        } else if (status === 422) {
          setError(
            typeof detail === 'string'
              ? detail
              : 'Please check the information and resume you provided.',
          );
        } else if (status === 404) {
          setError('This job is no longer available.');
        } else if (!err.response) {
          setError(
            'Unable to connect to the server. Please check your connection and try again.',
          );
        } else {
          setError(
            typeof detail === 'string'
              ? detail
              : 'Something went wrong while submitting your application.',
          );
        }
      } else {
        setError('Something went wrong. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isSubmitted) {
    return (
      <main className="careers-page">
        <header className="careers-header">
          <Link to="/" className="careers-brand">
            <span className="careers-brand-icon">
              <BriefcaseBusiness size={19} />
            </span>
            <span>HireFlow</span>
          </Link>

          <span className="careers-header-label">Application</span>
        </header>

        <section className="application-success">
          <div className="application-success-icon">
            <CheckCircle2 size={36} />
          </div>

          <span className="careers-eyebrow">APPLICATION SUBMITTED</span>

          <h1>Thank you, {fullName.split(' ')[0]}.</h1>

          <p>
            Your application has been successfully submitted to{' '}
            {organizationName}. Your resume and application details have been
            received.
          </p>

          <Link
            to={`/careers/${organizationSlug ?? ''}`}
            className="career-apply-button"
          >
            Back to careers
          </Link>
        </section>

        <footer className="careers-footer">
          <span>Powered by HireFlow</span>
          <span>Thoughtful hiring starts here.</span>
        </footer>
      </main>
    );
  }

  return (
    <main className="careers-page">
      <header className="careers-header">
        <Link to="/" className="careers-brand">
          <span className="careers-brand-icon">
            <BriefcaseBusiness size={19} />
          </span>
          <span>HireFlow</span>
        </Link>

        <span className="careers-header-label">Application</span>
      </header>

      <div className="application-container">
        <Link
          to={`/careers/${organizationSlug}/jobs/${jobId}`}
          className="career-back-link"
        >
          <ArrowLeft size={16} />
          Back to job details
        </Link>

        <div className="application-heading">
          <span className="careers-eyebrow">JOIN THE TEAM</span>
          <h1>Apply for this position</h1>

          <p>
            Complete the form below to share your experience and introduce
            yourself to {organizationName}.
          </p>
        </div>

        <form className="application-form" onSubmit={handleSubmit}>
          <section className="application-section">
            <div className="application-section-heading">
              <h2>Personal information</h2>
              <p>Tell us how we can get in touch with you.</p>
            </div>

            <div className="application-field">
              <label htmlFor="fullName">Full name *</label>
              <input
                id="fullName"
                type="text"
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                placeholder="Enter your full name"
                minLength={2}
                maxLength={120}
                autoComplete="name"
                required
              />
            </div>

            <div className="application-fields-grid">
              <div className="application-field">
                <label htmlFor="email">Email address *</label>
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="you@example.com"
                  autoComplete="email"
                  maxLength={254}
                  required
                />
              </div>

              <div className="application-field">
                <label htmlFor="phone">Phone number *</label>
                <input
                  id="phone"
                  type="tel"
                  value={phone}
                  onChange={(event) => setPhone(event.target.value)}
                  placeholder="Enter your phone number"
                  autoComplete="tel"
                  maxLength={25}
                  required
                />
              </div>
            </div>

            <div className="application-field">
              <label htmlFor="linkedin">LinkedIn profile</label>
              <input
                id="linkedin"
                type="url"
                value={linkedinUrl}
                onChange={(event) => setLinkedinUrl(event.target.value)}
                placeholder="https://linkedin.com/in/your-profile"
                maxLength={500}
              />
              <span className="application-field-hint">Optional</span>
            </div>
          </section>

          <section className="application-section">
            <div className="application-section-heading">
              <h2>Resume</h2>
              <p>Upload your latest resume in PDF format (maximum 5 MB).</p>
            </div>

            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,application/pdf"
              onChange={handleResumeChange}
              hidden
            />

            {resume ? (
              <div className="application-file-selected">
                <div className="application-file-icon">
                  <FileText size={20} />
                </div>

                <div className="application-file-info">
                  <strong>{resume.name}</strong>
                  <span>
                    {(resume.size / (1024 * 1024)).toFixed(2)} MB
                  </span>
                </div>

                <button
                  type="button"
                  className="application-remove-file"
                  onClick={() => {
                    setResume(null);

                    if (fileInputRef.current) {
                      fileInputRef.current.value = '';
                    }
                  }}
                  aria-label="Remove resume"
                >
                  <X size={18} />
                </button>
              </div>
            ) : (
              <button
                type="button"
                className="application-upload-area"
                onClick={() => fileInputRef.current?.click()}
              >
                <span className="application-upload-icon">
                  <Upload size={22} />
                </span>

                <strong>Upload your resume</strong>
                <span>Choose a PDF file from your device</span>
              </button>
            )}
          </section>

          <section className="application-section">
            <div className="application-section-heading">
              <h2>Cover letter</h2>

              <p>
                Tell us why you're interested in this opportunity. This field
                is optional.
              </p>
            </div>

            <div className="application-field">
              <textarea
                id="coverLetter"
                value={coverLetter}
                onChange={(event) => setCoverLetter(event.target.value)}
                placeholder="Introduce yourself and explain why you'd be a good fit..."
                rows={7}
                maxLength={5000}
              />

              <span className="application-field-hint">
                {coverLetter.length}/5000 characters
              </span>
            </div>
          </section>

          {error && (
            <div className="application-error" role="alert">
              {error}
            </div>
          )}

          <div className="application-submit-area">
            <p>
              By submitting, you confirm that the information provided is
              accurate.
            </p>

            <button
              type="submit"
              className="career-apply-button"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Submitting...' : 'Submit application'}

              {!isSubmitting && (
                <ArrowLeft
                  className="application-submit-arrow"
                  size={17}
                />
              )}
            </button>
          </div>
        </form>
      </div>

      <footer className="careers-footer">
        <span>Powered by HireFlow</span>
        <span>Thoughtful hiring starts here.</span>
      </footer>
    </main>
  );
}