import {
  ArrowRight,
  BriefcaseBusiness,
  CheckCircle2,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import './marketing/styles/marketing.css';

const previewCandidates: [string, string, string][] = [
  ['Alex Morgan', 'Product Designer', 'Review'],
  ['Sarah Chen', 'Frontend Engineer', 'Interview'],
  ['James Wilson', 'Backend Engineer', 'Review'],
];

export default function LandingPage() {
  return (
    <div className="marketing-page">
      <header className="marketing-header">
        <Link to="/" className="marketing-brand">
          <span className="marketing-brand-icon">
            <BriefcaseBusiness size={19} />
          </span>
          hireflow
        </Link>

        <div className="marketing-header-actions">
          <Link to="/login" className="marketing-signin">
            Sign in
          </Link>
          <Link to="/signup" className="marketing-get-started">
            Get started <ArrowRight size={15} />
          </Link>
        </div>

      </header>

      <main>
        <section className="marketing-hero">
          <div className="marketing-hero-content">
            <span className="marketing-eyebrow">
              RECRUITMENT, REIMAGINED
            </span>

            <h1>
              Build exceptional teams.
              <span>Find exceptional people.</span>
            </h1>

            <p>
              Bring your entire hiring process together. Discover talent,
              manage applications and make better hiring decisions with
              HireFlow.
            </p>

            <div className="marketing-hero-actions">
              <Link to="/signup" className="marketing-primary-button">
                I'm hiring <ArrowRight size={17} />
              </Link>

              <Link
                to="/careers"
                className="marketing-secondary-button"
              >
                I'm looking for a job
              </Link>
            </div>

            <div className="marketing-trust-points">
              <span>
                <CheckCircle2 size={15} /> Organized hiring
              </span>
              <span>
                <CheckCircle2 size={15} /> One connected workspace
              </span>
            </div>
          </div>

          <div className="marketing-hero-visual">
            <div className="marketing-preview-window">
              <div className="preview-window-header">
                <div className="preview-window-dots">
                  <span />
                  <span />
                  <span />
                </div>
                <span>HireFlow Workspace</span>
              </div>

              <div className="preview-window-content">
                <div className="preview-sidebar">
                  <div className="preview-logo">H</div>
                  <span className="preview-nav-active" />
                  <span />
                  <span />
                  <span />
                </div>

                <div className="preview-dashboard">
                  <div className="preview-dashboard-heading">
                    <div>
                      <span>WORKSPACE OVERVIEW</span>
                      <strong>Your hiring at a glance.</strong>
                    </div>
                    <div className="preview-avatar">JD</div>
                  </div>

                  <div className="preview-metrics">
                    <div>
                      <span>Open positions</span>
                      <strong>12</strong>
                    </div>
                    <div>
                      <span>Candidates</span>
                      <strong>248</strong>
                    </div>
                    <div>
                      <span>Interviews</span>
                      <strong>18</strong>
                    </div>
                  </div>

                  <div className="preview-table">
                    <div className="preview-table-heading">
                      <strong>Recent applications</strong>
                      <span>View all</span>
                    </div>

                    {previewCandidates.map(([name, role, status]) => (
                      <div className="preview-table-row" key={name}>
                        <div className="preview-candidate-avatar">
                          {name.charAt(0)}
                        </div>

                        <div className="preview-candidate-info">
                          <strong>{name}</strong>
                          <span>{role}</span>
                        </div>

                        <span className="preview-status">{status}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            <div className="marketing-floating-note">
              <CheckCircle2 size={18} />
              <div>
                <strong>Everything in one place</strong>
                <span>Your hiring workflow, connected.</span>
              </div>
            </div>
          </div>
        </section>

      </main>

      <footer className="marketing-footer">
        <Link to="/" className="marketing-brand">
          <span className="marketing-brand-icon">
            <BriefcaseBusiness size={17} />
          </span>
          hireflow
        </Link>

        <span>Build exceptional teams. Find exceptional people.</span>

        <span>© {new Date().getFullYear()} HireFlow</span>
      </footer>
    </div>
  );
}