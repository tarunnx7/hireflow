import { useCallback, useEffect, useState } from 'react';
import {
  Upload,
  FileText,
  Eye,
  RefreshCw,
  CheckCircle,
  Clock,
  Download,
  Trash2,
  BrainCircuit,
  Loader2,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';

import { api } from '../../../services/api';

import {
  getCandidateResumes,
  uploadCandidateResume,
  downloadCandidateResume,
  deleteCandidateResume,
} from '../services/resumeService';

import type { Resume } from '../types/resume';

import ResumePreviewModal from './ResumePreviewModal';

interface Props {
  candidateId: string;
}

interface ParsedPersonalInformation {
  full_name: string | null;
  email: string | null;
  phone: string | null;
  location: string | null;
}

interface ResumeParsingResult {
  candidate_id: string;
  resume_id: string;
  email: string | null;
  phone: string | null;
  skills: string[];
  word_count: number;

  personal_information?: ParsedPersonalInformation;
  professional_summary?: string | null;
  experience?: Array<string | { description: string }>;
education?: Array<string | { description: string }>;
projects?: Array<string | { description: string }>;
  certifications?: string[];
  years_of_experience?: number | null;
  text?: string;
}

function formatSize(bytes: number): string {
  return bytes < 1024 * 1024
    ? `${(bytes / 1024).toFixed(1)} KB`
    : `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function ParsedSection({
  title,
  items,
}: {
  title: string;
  items: Array<string | { description: string }>;
}) {
  if (!items.length) return null;

  return (
    <div className="resume-parsed-section">
      <h4>{title}</h4>

      <ul>
        {items.map((item, index) => (
          <li key={`${title}-${index}`}>
            {typeof item === 'string' ? item : item.description}
          </li>
        ))}
      </ul>
    </div>
  );
}
export default function ResumeManager({ candidateId }: Props) {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedResume, setSelectedResume] =
    useState<Resume | null>(null);

  const [isLoading, setIsLoading] = useState(true);
  const [isUploading, setIsUploading] = useState(false);

  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [parsingId, setParsingId] = useState<string | null>(null);

  const [parsedResults, setParsedResults] = useState<
    Record<string, ResumeParsingResult>
  >({});

  const [expandedResults, setExpandedResults] = useState<
    Record<string, boolean>
  >({});

  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadResumes = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await getCandidateResumes(candidateId);
      setResumes(response.items);
    } catch {
      setError('Unable to load candidate resumes.');
    } finally {
      setIsLoading(false);
    }
  }, [candidateId]);

  useEffect(() => {
    void loadResumes();
  }, [loadResumes]);

  async function handleUpload(
    event: React.ChangeEvent<HTMLInputElement>,
  ) {
    const file = event.target.files?.[0];

    if (!file) return;

    const allowedExtensions = /\.(pdf|doc|docx)$/i;

    if (!allowedExtensions.test(file.name)) {
      setError('Only PDF, DOC, and DOCX files are allowed.');
      event.target.value = '';
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError('Maximum resume size is 10 MB.');
      event.target.value = '';
      return;
    }

    setIsUploading(true);
    setError(null);
    setSuccess(null);

    try {
      await uploadCandidateResume(candidateId, file);

      setSuccess('Resume uploaded successfully.');
      await loadResumes();
    } catch {
      setError('Resume upload failed. Please try again.');
    } finally {
      setIsUploading(false);
      event.target.value = '';
    }
  }

  async function handleDownload(resume: Resume) {
    try {
      const blob = await downloadCandidateResume(
        candidateId,
        resume.id,
      );

      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');

      link.href = url;
      link.download = resume.original_filename;

      document.body.appendChild(link);
      link.click();
      link.remove();

      URL.revokeObjectURL(url);
    } catch {
      setError('Unable to download resume.');
    }
  }

  async function handleDelete(resume: Resume) {
    if (
      !window.confirm(
        `Delete ${resume.original_filename}? This action cannot be undone.`,
      )
    ) {
      return;
    }

    setDeletingId(resume.id);
    setError(null);
    setSuccess(null);

    try {
      await deleteCandidateResume(candidateId, resume.id);

      if (selectedResume?.id === resume.id) {
        setSelectedResume(null);
      }

      setParsedResults((current) => {
        const updated = { ...current };
        delete updated[resume.id];
        return updated;
      });

      setSuccess('Resume deleted successfully.');
      await loadResumes();
    } catch {
      setError('Unable to delete resume.');
    } finally {
      setDeletingId(null);
    }
  }

  async function handleParse(resume: Resume) {
    if (parsingId) return;

    setParsingId(resume.id);
    setError(null);
    setSuccess(null);

    try {
      const response = await api.get<ResumeParsingResult>(
  `/api/ai/candidates/${candidateId}/resumes/${resume.id}/parse`,
   );

      setParsedResults((current) => ({
        ...current,
        [resume.id]: response.data,
      }));

      setExpandedResults((current) => ({
        ...current,
        [resume.id]: true,
      }));

      setSuccess('Resume analyzed successfully.');
    } catch (err: unknown) {
      const message =
        typeof err === 'object' &&
        err !== null &&
        'response' in err
          ? (
              err as {
                response?: {
                  data?: {
                    detail?: string;
                  };
                };
              }
            ).response?.data?.detail
          : undefined;

      setError(
        message || 'Unable to analyze resume. Please try again.',
      );
    } finally {
      setParsingId(null);
    }
  }

  function toggleResults(resumeId: string) {
    setExpandedResults((current) => ({
      ...current,
      [resumeId]: !current[resumeId],
    }));
  }

  return (
    <section className="resume-manager">
      <div className="resume-manager-header">
        <div>
          <h2>Resumes</h2>
          <p>Manage and analyze candidate resume versions.</p>
        </div>

        <div className="resume-manager-actions">
          <button
            type="button"
            className="resume-refresh-button"
            onClick={() => void loadResumes()}
            disabled={isLoading}
            title="Refresh resumes"
          >
            <RefreshCw size={16} />
          </button>

          <label className="resume-upload-button">
            <Upload size={16} />
            {isUploading ? 'Uploading...' : 'Upload resume'}

            <input
              type="file"
              accept=".pdf,.doc,.docx"
              hidden
              disabled={isUploading}
              onChange={(event) => void handleUpload(event)}
            />
          </label>
        </div>
      </div>

      {error && (
        <div className="resume-message error" role="alert">
          {error}
        </div>
      )}

      {success && (
        <div className="resume-message success" role="status">
          {success}
        </div>
      )}

      {isLoading ? (
        <div className="resume-empty">Loading resumes...</div>
      ) : resumes.length === 0 ? (
        <div className="resume-empty">
          <FileText size={34} />
          <h3>No resumes uploaded</h3>
          <p>Upload the candidate's first resume.</p>
        </div>
      ) : (
        <div className="resume-list">
          {resumes.map((resume) => {
            const parsed = parsedResults[resume.id];
            const isExpanded = expandedResults[resume.id];
            const isParsing = parsingId === resume.id;

            return (
              <article className="resume-card" key={resume.id}>
                <div className="resume-file-icon">
                  <FileText size={23} />
                </div>

                <div className="resume-file-details">
                  <div className="resume-file-title">
                    <strong>{resume.original_filename}</strong>

                    {resume.is_current && (
                      <span className="resume-current-badge">
                        <CheckCircle size={13} />
                        Current
                      </span>
                    )}
                  </div>

                  <div className="resume-file-meta">
                    <span>Version {resume.version}</span>

                    <span>{formatSize(resume.file_size)}</span>

                    <span>
                      <Clock size={12} />
                      {new Date(
                        resume.uploaded_at,
                      ).toLocaleDateString()}
                    </span>
                  </div>
                </div>

                <div className="resume-card-actions">
                  <button
                    type="button"
                    onClick={() => setSelectedResume(resume)}
                    title="Preview"
                  >
                    <Eye size={17} />
                  </button>

                  <button
                    type="button"
                    onClick={() => void handleDownload(resume)}
                    title="Download"
                  >
                    <Download size={17} />
                  </button>

                  <button
                    type="button"
                    onClick={() => void handleDelete(resume)}
                    disabled={deletingId === resume.id}
                    title="Delete"
                  >
                    <Trash2 size={17} />
                  </button>
                </div>

                <div className="resume-ai-actions">
                  <button
                    type="button"
                    className="resume-ai-button"
                    onClick={() => void handleParse(resume)}
                    disabled={isParsing}
                  >
                    {isParsing ? (
                      <Loader2 size={15} className="resume-ai-spinner" />
                    ) : (
                      <BrainCircuit size={15} />
                    )}

                    {isParsing
                      ? 'Analyzing...'
                      : parsed
                        ? 'Analyze again'
                        : 'Analyze resume'}
                  </button>

                  {parsed && (
                    <button
                      type="button"
                      className="resume-ai-toggle"
                      onClick={() => toggleResults(resume.id)}
                    >
                      {isExpanded ? (
                        <>
                          Hide results <ChevronUp size={15} />
                        </>
                      ) : (
                        <>
                          View results <ChevronDown size={15} />
                        </>
                      )}
                    </button>
                  )}
                </div>

                {parsed && isExpanded && (
                  <div className="resume-parsed-results">
                    <div className="resume-parsed-header">
                      <BrainCircuit size={19} />
                      <div>
                        <h3>AI Resume Analysis</h3>
                        <p>
                          Extracted information from this resume.
                        </p>
                      </div>
                    </div>

                    <div className="resume-parsed-stats">
                      <div>
                        <strong>{parsed.word_count}</strong>
                        <span>Words extracted</span>
                      </div>

                      <div>
                        <strong>{parsed.skills.length}</strong>
                        <span>Skills identified</span>
                      </div>

                      {parsed.years_of_experience !== null &&
                        parsed.years_of_experience !== undefined && (
                          <div>
                            <strong>
                              {parsed.years_of_experience}
                            </strong>
                            <span>Years of experience</span>
                          </div>
                        )}
                    </div>

                    {parsed.personal_information && (
                      <div className="resume-parsed-section">
                        <h4>Personal information</h4>

                        <div className="resume-parsed-personal">
                          {parsed.personal_information.full_name && (
                            <p>
                              <strong>Name:</strong>{' '}
                              {parsed.personal_information.full_name}
                            </p>
                          )}

                          {parsed.personal_information.email && (
                            <p>
                              <strong>Email:</strong>{' '}
                              {parsed.personal_information.email}
                            </p>
                          )}

                          {parsed.personal_information.phone && (
                            <p>
                              <strong>Phone:</strong>{' '}
                              {parsed.personal_information.phone}
                            </p>
                          )}

                          {parsed.personal_information.location && (
                            <p>
                              <strong>Location:</strong>{' '}
                              {parsed.personal_information.location}
                            </p>
                          )}
                        </div>
                      </div>
                    )}

                    {(parsed.email || parsed.phone) &&
                      !parsed.personal_information && (
                        <div className="resume-parsed-section">
                          <h4>Contact information</h4>

                          {parsed.email && <p>Email: {parsed.email}</p>}
                          {parsed.phone && <p>Phone: {parsed.phone}</p>}
                        </div>
                      )}

                    {parsed.professional_summary && (
                      <div className="resume-parsed-section">
                        <h4>Professional summary</h4>
                        <p>{parsed.professional_summary}</p>
                      </div>
                    )}

                    <div className="resume-parsed-section">
                      <h4>Skills identified</h4>

                      {parsed.skills.length > 0 ? (
                        <div className="resume-parsed-skills">
                          {parsed.skills.map((skill) => (
                            <span key={skill}>{skill}</span>
                          ))}
                        </div>
                      ) : (
                        <p>No skills identified.</p>
                      )}
                    </div>

                    <ParsedSection
                      title="Experience"
                      items={parsed.experience || []}
                    />

                    <ParsedSection
                      title="Education"
                      items={parsed.education || []}
                    />

                    <ParsedSection
                      title="Projects"
                      items={parsed.projects || []}
                    />

                    <ParsedSection
                      title="Certifications"
                      items={parsed.certifications || []}
                    />
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}

      <ResumePreviewModal
        candidateId={candidateId}
        resume={selectedResume}
        onClose={() => setSelectedResume(null)}
      />
    </section>
  );
}