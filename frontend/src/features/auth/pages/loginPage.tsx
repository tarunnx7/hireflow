import { useState, type FormEvent } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ArrowRight, BriefcaseBusiness, Eye, EyeOff } from 'lucide-react';

import { useAuth } from '../context/useAuth';

export default function LoginPage() {
  const { login, isLoading } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const registrationSuccess = Boolean((location.state as { registrationSuccess?: boolean } | null)?.registrationSuccess);

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');

    try {
      await login({ email, password });
      navigate('/app', { replace: true });
    } catch {
      setError('Unable to sign in. Check your credentials and try again.');
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-brand-panel">
        <Link to="/login" className="auth-brand">
          <span className="auth-brand-icon">
            <BriefcaseBusiness size={21} />
          </span>
          <span>hireflow</span>
        </Link>

        <div className="auth-brand-content">
          <span className="auth-eyebrow">RECRUITMENT, REIMAGINED</span>

          <h1>
            Great teams
            <br />
            start with
            <br />
            <span>great people.</span>
          </h1>

          <p>
            Bring your hiring process together. Discover talent,
            manage applications and build teams with clarity.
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
            <span className="auth-eyebrow">WELCOME BACK</span>
            <h2>Sign in to HireFlow</h2>
            <p>Enter your account details to continue.</p>
            {registrationSuccess && (
              <div className="auth-success" role="status">Account created successfully. Sign in to continue.</div>
            )}
          </div>

          <form className="auth-form" onSubmit={handleSubmit}>
            {error && (
              <div className="auth-error" role="alert">
                {error}
              </div>
            )}

            <div className="auth-field">
              <label htmlFor="email">Work email</label>
              <input
                id="email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="name@company.com"
                autoComplete="email"
                required
              />
            </div>

            <div className="auth-field">
              <div className="auth-label-row">
                <label htmlFor="password">Password</label>
              </div>

              <div className="auth-password-wrapper">
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Enter your password"
                  autoComplete="current-password"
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
            </div>

            <button
              type="submit"
              className="auth-submit-button"
              disabled={isLoading}
            >
              {isLoading ? 'Signing in...' : 'Sign in'}
              {!isLoading && <ArrowRight size={17} />}
            </button>
          </form>

          <div className="auth-footer">
            Don't have an account? <Link to="/signup">Create an account</Link>
          </div>

          <p className="auth-legal">
            By continuing, you agree to HireFlow's terms and privacy policy.
          </p>
        </div>
      </section>
    </main>
  );
}