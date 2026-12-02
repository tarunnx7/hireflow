import { useState, type FormEvent } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { ArrowRight, BriefcaseBusiness } from 'lucide-react';
import { api } from '../../../services/api';

export default function AcceptInvitationPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get('token') ?? '';

  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [isAccepted, setIsAccepted] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setIsSubmitting(true);

    try {
      await api.post('/api/v1/team/accept-invitation', {
        token,
        full_name: fullName.trim(),
        password,
      });
      setIsAccepted(true);
    } catch (requestError: unknown) {
      const response = (requestError as { response?: { data?: { detail?: string } } })?.response;
      setError(response?.data?.detail ?? 'Unable to accept this invitation. It may be invalid or expired.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-brand-panel">
        <Link to="/" className="auth-brand">
          <span className="auth-brand-icon"><BriefcaseBusiness size={21} /></span>
          <span>hireflow</span>
        </Link>
        <div className="auth-brand-content">
          <span className="auth-eyebrow">YOUR TEAM, CONNECTED</span>
          <h1>Join your<br /><span>HireFlow</span><br />workspace.</h1>
          <p>Complete your invitation to collaborate with your organization.</p>
        </div>
        <div className="auth-brand-footer">A better way to build exceptional teams.</div>
      </section>

      <section className="auth-form-panel">
        <div className="auth-form-container">
          <div className="auth-mobile-brand"><BriefcaseBusiness size={21} /><span>hireflow</span></div>
          {isAccepted ? (
            <div className="auth-heading">
              <span className="auth-eyebrow">INVITATION ACCEPTED</span>
              <h2>You're part of the team.</h2>
              <p>Your Member account has been created. Sign in to continue.</p>
              <button type="button" className="auth-submit-button" onClick={() => navigate('/login', { replace: true })}>
                Go to sign in <ArrowRight size={17} />
              </button>
            </div>
          ) : !token ? (
            <div className="auth-heading">
              <span className="auth-eyebrow">INVITATION LINK</span>
              <h2>Invalid invitation</h2>
              <p>This link is missing its invitation token. Ask your administrator for a new link.</p>
              <Link to="/login">Go to sign in</Link>
            </div>
          ) : (
            <>
              <div className="auth-heading">
                <span className="auth-eyebrow">TEAM INVITATION</span>
                <h2>Accept your invitation</h2>
                <p>Create your account to join the organization as a Member.</p>
              </div>
              <form className="auth-form" onSubmit={(event) => void handleSubmit(event)}>
                {error && <div className="auth-error" role="alert">{error}</div>}
                <div className="auth-field">
                  <label htmlFor="invite-full-name">Full name</label>
                  <input id="invite-full-name" value={fullName} onChange={(event) => setFullName(event.target.value)} autoComplete="name" minLength={2} maxLength={120} required />
                </div>
                <div className="auth-field">
                  <label htmlFor="invite-password">Create password</label>
                  <input id="invite-password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="new-password" minLength={8} maxLength={128} required />
                </div>
                <button type="submit" className="auth-submit-button" disabled={isSubmitting}>
                  {isSubmitting ? 'Accepting invitation...' : 'Accept invitation'}
                  {!isSubmitting && <ArrowRight size={17} />}
                </button>
              </form>
            </>
          )}
        </div>
      </section>
    </main>
  );
}
