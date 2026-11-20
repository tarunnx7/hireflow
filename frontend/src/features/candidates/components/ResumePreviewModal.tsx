import { useEffect, useState } from 'react';
import { X, Download, FileText, LoaderCircle } from 'lucide-react';

import { downloadCandidateResume } from '../services/resumeService';
import type { Resume } from '../types/resume';

interface Props {
  candidateId: string;
  resume: Resume | null;
  onClose: () => void;
}

export default function ResumePreviewModal({
  candidateId,
  resume,
  onClose,
}: Props) {
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!resume) return;

    let active = true;
    let objectUrl: string | null = null;

    async function loadPreview() {
      if (!resume || resume.content_type !== 'application/pdf') {
        setError('Preview is available only for PDF resumes.');
        return;
      }

      setIsLoading(true);
      setError(null);

      try {
        const blob = await downloadCandidateResume(
          candidateId,
          resume.id,
        );

        if (!active) return;

        objectUrl = URL.createObjectURL(blob);
        setPreviewUrl(objectUrl);
      } catch {
        if (active) {
          setError('Unable to load resume preview.');
        }
      } finally {
        if (active) setIsLoading(false);
      }
    }

    void loadPreview();

    return () => {
      active = false;

      if (objectUrl) {
        URL.revokeObjectURL(objectUrl);
      }
    };
  }, [candidateId, resume]);

  if (!resume) return null;

  return (
    <div className="resume-modal-overlay" onClick={onClose}>
      <div
        className="resume-modal"
        onClick={(event) => event.stopPropagation()}
      >
        <header className="resume-modal-header">
          <div>
            <FileText size={20} />
            <h2>{resume.original_filename}</h2>
          </div>

          <button type="button" onClick={onClose}>
            <X size={20} />
          </button>
        </header>

        <div className="resume-modal-toolbar">
          <span>Version {resume.version}</span>

          <button
            type="button"
            onClick={() => {
              const link = document.createElement('a');

              if (previewUrl) {
                link.href = previewUrl;
                link.download = resume.original_filename;
                link.click();
              }
            }}
            disabled={!previewUrl}
          >
            <Download size={16} />
            Download
          </button>
        </div>

        <div className="resume-modal-body">
          {isLoading && (
            <div className="resume-preview-loading">
              <LoaderCircle size={25} />
              Loading preview...
            </div>
          )}

          {error && <p className="resume-preview-error">{error}</p>}

          {previewUrl && (
            <iframe
              src={previewUrl}
              title={`Preview of ${resume.original_filename}`}
              className="resume-pdf-frame"
            />
          )}
        </div>
      </div>
    </div>
  );
}