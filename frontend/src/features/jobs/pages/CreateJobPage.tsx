import { useState, type FormEvent } from 'react';
import { ArrowLeft, BriefcaseBusiness } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

import { createJob } from '../services/jobService';
import type { CreateJobRequest, EmploymentType } from '../types/job';

const employmentTypes: { value: EmploymentType; label: string }[] = [
  { value: 'full_time', label: 'Full-time' },
  { value: 'part_time', label: 'Part-time' },
  { value: 'contract', label: 'Contract' },
  { value: 'internship', label: 'Internship' },
];

export default function CreateJobPage() {
  const navigate = useNavigate();

  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [location, setLocation] = useState('');
  const [employmentType, setEmploymentType] =
    useState<EmploymentType>('full_time');
  const [minSalary, setMinSalary] = useState('');
  const [maxSalary, setMaxSalary] = useState('');
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');

    const submitter = (event.nativeEvent as SubmitEvent)
  .submitter as HTMLButtonElement | null;

    const submitStatus = submitter?.value === 'open' ? 'open' : 'draft';

    const minimum = minSalary === '' ? null : Number(minSalary);
    const maximum = maxSalary === '' ? null : Number(maxSalary);

    if (
      minimum !== null &&
      maximum !== null &&
      minimum > maximum
    ) {
      setError('Minimum salary cannot exceed maximum salary.');
      return;
    }

    const payload: CreateJobRequest = {
      title: title.trim(),
      description: description.trim(),
      location: location.trim() || null,
      employment_type: employmentType,
      status: submitStatus,
      min_salary: minimum,
      max_salary: maximum,
    };

    setIsSubmitting(true);

    try {
      await createJob(payload);
      navigate('/app/jobs', { replace: true });
    } catch {
      setError('Unable to create the job. Please check your details and try again.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="create-job-page">
      <Link to="/app/jobs" className="create-job-back">
        <ArrowLeft size={16} />
        Back to jobs
      </Link>

      <header className="create-job-header">
        <div className="create-job-icon">
          <BriefcaseBusiness size={21} />
        </div>

        <div>
          <span className="dashboard-eyebrow">RECRUITMENT WORKSPACE</span>
          <h1>Create a job</h1>
          <p>Define a new position for your organization.</p>
        </div>
      </header>

      <form className="create-job-form" onSubmit={handleSubmit}>
        <section className="create-job-section">
          <div className="create-job-section-heading">
            <h2>Position details</h2>
            <p>Provide the essential information about this role.</p>
          </div>

          <div className="create-job-fields">
            <div className="create-job-field full-width">
              <label htmlFor="jobTitle">Job title *</label>
              <input
                id="jobTitle"
                type="text"
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                placeholder="e.g. Senior Software Engineer"
                minLength={2}
                maxLength={150}
                required
              />
            </div>

            <div className="create-job-field">
              <label htmlFor="employmentType">Employment type *</label>
              <select
                id="employmentType"
                value={employmentType}
                onChange={(event) =>
                  setEmploymentType(event.target.value as EmploymentType)
                }
                required
              >
                {employmentTypes.map((type) => (
                  <option key={type.value} value={type.value}>
                    {type.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="create-job-field">
              <label htmlFor="jobLocation">Location</label>
              <input
                id="jobLocation"
                type="text"
                value={location}
                onChange={(event) => setLocation(event.target.value)}
                placeholder="e.g. Delhi, India or Remote"
                maxLength={150}
              />
            </div>

            <div className="create-job-field full-width">
              <label htmlFor="jobDescription">Job description *</label>
              <textarea
                id="jobDescription"
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                placeholder="Describe the role, responsibilities, requirements and qualifications..."
                rows={8}
                required
              />
            </div>
          </div>
        </section>

        <section className="create-job-section">
          <div className="create-job-section-heading">
            <h2>Compensation</h2>
            <p>Salary information is optional.</p>
          </div>

          <div className="create-job-fields">
            <div className="create-job-field">
              <label htmlFor="minSalary">Minimum salary</label>
              <input
                id="minSalary"
                type="number"
                min="0"
                step="1"
                value={minSalary}
                onChange={(event) => setMinSalary(event.target.value)}
                placeholder="e.g. 500000"
              />
            </div>

            <div className="create-job-field">
              <label htmlFor="maxSalary">Maximum salary</label>
              <input
                id="maxSalary"
                type="number"
                min="0"
                step="1"
                value={maxSalary}
                onChange={(event) => setMaxSalary(event.target.value)}
                placeholder="e.g. 900000"
              />
            </div>
          </div>
        </section>

        {error && (
          <div className="create-job-error" role="alert">
            {error}
          </div>
        )}

        <footer className="create-job-actions">
          <Link to="/app/jobs" className="create-job-cancel">
            Cancel
          </Link>

          <button
  type="submit"
  value="draft"
  disabled={isSubmitting}
  className="existing-button-class"
>
  Save as draft
</button>

<button
  type="submit"
  value="open"
  disabled={isSubmitting}
  className="existing-button-class"
>
  {isSubmitting ? 'Publishing...' : 'Publish job'}
</button>
        </footer>
      </form>
    </div>
  );
}