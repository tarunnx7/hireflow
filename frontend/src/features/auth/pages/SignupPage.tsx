import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  BriefcaseBusiness,
  Eye,
  EyeOff,
} from 'lucide-react';

import { useAuth } from '../context/useAuth';

export default function SignupPage() {
  const { signup, isLoading } = useAuth();
  const navigate = useNavigate();

  const [organizationName, setOrganizationName] = useState('');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');

    try {
      await signup({
        organization_name: organizationName,
        full_name: fullName,
        email,
        password,
      });

      navigate('/login', { replace: true, state: { registrationSuccess: true } });
    } catch {
      setError('Unable to create your account. Please try again.');
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-brand-panel">
        <Link to="/signup" className="auth-brand">
          <span className="auth-brand-icon">
            <BriefcaseBusiness size={21} />
          </span>
          <span>hireflow</span>
        </Link>

        <div className="auth-brand-content">
          <span className="auth-eyebrow">BUILD BETTER TEAMS</span>

          <h1>
            Your next
            <br />
            great hire
            <br />
            <span>starts here.</span>
          </h1>

          <p>
            Create your recruitment workspace and bring your
            entire hiring process into one place.
          </p>
        </div>

        <div className="auth-brand-footer">
          A better way to build exceptional teams.
        </div>
      </section>

      <section className="auth-form-panel">
        <div className="auth-form-container">
          <div className="auth-mobile-brand">
            <BriefcaseBusiness size={21} />
            <span>hireflow</span>
          </div>

          <div className="auth-heading">
            <span className="auth-eyebrow">GET STARTED</span>
            <h2>Create your workspace</h2>
            <p>Set up your organization to start hiring.</p>
          </div>

          <form className="auth-form" onSubmit={handleSubmit}>
            {error && (
              <div className="auth-error" role="alert">
                {error}
              </div>
            )}

            <div className="auth-field">
              <label htmlFor="organizationName">
                Organization name
              </label>
              <input
                id="organizationName"
                type="text"
                value={organizationName}
                onChange={(event) =>
                  setOrganizationName(event.target.value)
                }
                placeholder="Your company name"
                autoComplete="organization"
                minLength={2}
                maxLength={150}
                required
              />
            </div>

            <div className="auth-field">
              <label htmlFor="fullName">Your full name</label>
              <input
                id="fullName"
                type="text"
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                placeholder="Enter your full name"
                autoComplete="name"
                minLength={2}
                maxLength={150}
                required
              />
            </div>

            <div className="auth-field">
              <label htmlFor="signupEmail">Work email</label>
              <input
                id="signupEmail"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="name@company.com"
                autoComplete="email"
                required
              />
            </div>

            <div className="auth-field">
              <label htmlFor="signupPassword">Password</label>

              <div className="auth-password-wrapper">
                <input
                  id="signupPassword"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Create a password"
                  autoComplete="new-password"
                  minLength={8}
                  maxLength={128}
                  required
                />

                <button
                  type="button"
                  className="auth-password-toggle"
                  onClick={() => setShowPassword((visible) => !visible)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                </button>
              </div>

              <span className="auth-field-hint">
                Use at least 8 characters.
              </span>
            </div>

            <button
              type="submit"
              className="auth-submit-button"
              disabled={isLoading}
            >
              {isLoading ? 'Creating workspace...' : 'Create workspace'}
              {!isLoading && <ArrowRight size={17} />}
            </button>
          </form>

          <div className="auth-footer">
            Already have an account? <Link to="/login">Sign in</Link>
          </div>

          <p className="auth-legal">
            By continuing, you agree to HireFlow's terms and privacy policy.
          </p>
        </div>
      </section>
    </main>
  );
}