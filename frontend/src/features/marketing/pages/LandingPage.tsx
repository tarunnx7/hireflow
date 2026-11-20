import {
  ArrowRight,
  BriefcaseBusiness,
  Users,
  CalendarCheck,
  ChartNoAxesCombined,
  CheckCircle2,
  Menu,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import './marketing/styles/marketing.css';

const features = [
  {
    icon: BriefcaseBusiness,
    title: 'Job management',
    description:
      'Create, publish and manage job openings from one organized workspace.',
  },
  {
    icon: Users,
    title: 'Candidate management',
    description:
      'Keep candidate profiles, applications and recruitment history together.',
  },
  {
    icon: CalendarCheck,
    title: 'Interview coordination',
    description:
      'Organize interviews and keep hiring teams aligned throughout the process.',
  },
  {
    icon: ChartNoAxesCombined,
    title: 'Hiring insights',
    description:
      'Understand your recruitment pipeline and make informed hiring decisions.',
  },
];

const previewCandidates: [string, string, string][] = [
  ['Alex Morgan', 'Product Designer', 'Review'],
  ['Sarah Chen', 'Frontend Engineer', 'Interview'],
  ['James Wilson', 'Backend Engineer', 'Review'],
];

export default function LandingPage() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <div className="marketing-page">
      <header className="marketing-header">
        <Link to="/" className="marketing-brand">
          <span className="marketing-brand-icon">
            <BriefcaseBusiness size={19} />
          </span>
          hireflow
        </Link>

        <nav className={`marketing-nav ${menuOpen ? 'open' : ''}`}>
          <a href="#features" onClick={() => setMenuOpen(false)}>
            Features
          </a>
          <a href="#how-it-works" onClick={() => setMenuOpen(false)}>
            How it works
          </a>
          <a href="#for-candidates" onClick={() => setMenuOpen(false)}>
            For candidates
          </a>
        </nav>

        <div className="marketing-header-actions">
          <Link to="/login" className="marketing-signin">
            Sign in
          </Link>
          <Link to="/signup" className="marketing-get-started">
            Get started <ArrowRight size={15} />
          </Link>
        </div>

        <button
          type="button"
          className="marketing-menu-toggle"
          onClick={() => setMenuOpen((open) => !open)}
          aria-label={menuOpen ? 'Close navigation' : 'Open navigation'}
          aria-expanded={menuOpen}
        >
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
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

        <section className="marketing-audience">
          <div>
            <span className="marketing-eyebrow">ONE PLATFORM</span>
            <h2>Two sides of better hiring.</h2>
            <p>
              Whether you're building a team or looking for your next
              opportunity, HireFlow brings the experience together.
            </p>
          </div>

          <div className="marketing-audience-options">
            <Link to="/signup" className="audience-option">
              <div className="audience-icon">
                <BriefcaseBusiness size={22} />
              </div>

              <div>
                <h3>For organizations</h3>
                <p>
                  Manage recruitment, coordinate your team and discover
                  great candidates.
                </p>
                <span>
                  Build your hiring workspace <ArrowRight size={15} />
                </span>
              </div>
            </Link>

            <Link to="/careers" className="audience-option">
              <div className="audience-icon">
                <Users size={22} />
              </div>

              <div>
                <h3>For job seekers</h3>
                <p>
                  Explore opportunities and apply for positions at
                  organizations using HireFlow.
                </p>
                <span>
                  Explore opportunities <ArrowRight size={15} />
                </span>
              </div>
            </Link>
          </div>
        </section>

        <section className="marketing-features" id="features">
          <div className="marketing-section-heading">
            <span className="marketing-eyebrow">THE HIRING WORKSPACE</span>
            <h2>Everything your hiring process needs.</h2>
            <p>
              From the first job opening to the final hiring decision,
              keep your recruitment organized.
            </p>
          </div>

          <div className="marketing-feature-grid">
            {features.map(({ icon: Icon, title, description }) => (
              <article className="marketing-feature" key={title}>
                <div className="marketing-feature-icon">
                  <Icon size={21} />
                </div>
                <h3>{title}</h3>
                <p>{description}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="marketing-how" id="how-it-works">
          <div className="marketing-section-heading">
            <span className="marketing-eyebrow">GETTING STARTED</span>
            <h2>A clearer way to hire.</h2>
          </div>

          <div className="marketing-steps">
            <div>
              <span>01</span>
              <h3>Create your workspace</h3>
              <p>Set up your organization and invite your hiring team.</p>
            </div>

            <div>
              <span>02</span>
              <h3>Publish opportunities</h3>
              <p>Create job openings and make them available to candidates.</p>
            </div>

            <div>
              <span>03</span>
              <h3>Build your team</h3>
              <p>Review applicants, coordinate interviews and make decisions.</p>
            </div>
          </div>
        </section>

        <section className="marketing-candidate-cta" id="for-candidates">
          <div>
            <span className="marketing-eyebrow">YOUR NEXT OPPORTUNITY</span>
            <h2>Your next career move starts here.</h2>
            <p>
              Discover opportunities from organizations hiring through
              HireFlow.
            </p>
          </div>

          <Link to="/careers" className="marketing-secondary-button">
            Explore opportunities <ArrowRight size={16} />
          </Link>
        </section>

        <section className="marketing-final-cta">
          <span className="marketing-eyebrow">START WITH HIRE FLOW</span>
          <h2>Great teams don't happen by accident.</h2>
          <p>Give your hiring process the workspace it deserves.</p>

          <Link to="/signup" className="marketing-primary-button">
            Create your workspace <ArrowRight size={17} />
          </Link>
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