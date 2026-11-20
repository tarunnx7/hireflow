import { useState } from "react";
import { matchCandidatesToJob } from "../services/matchingService";
import type {
  CandidateMatch,
  JobMatchResponse,
} from "../types/matching";
import "../styles/matching.css";

interface JobCandidateMatchingProps {
  jobId: string;
  jobTitle?: string;
}

function getScoreClass(score: number): string {
  if (score >= 80) return "match-score-high";
  if (score >= 60) return "match-score-medium";
  return "match-score-low";
}

function ScoreBreakdown({
  breakdown,
}: {
  breakdown: CandidateMatch["score_breakdown"];
}) {
  const items = [
    {
      label: "Required skills",
      value: breakdown.required_skills,
    },
    {
      label: "Preferred skills",
      value: breakdown.preferred_skills,
    },
    {
      label: "Technical skills",
      value: breakdown.technical_skills,
    },
    {
      label: "Job relevance",
      value: breakdown.job_relevance,
    },
    {
      label: "Experience evidence",
      value: breakdown.experience_evidence,
    },
  ];

  return (
    <div className="match-breakdown">
      {items.map((item) => (
        <div className="match-breakdown-item" key={item.label}>
          <div className="match-breakdown-heading">
            <span>{item.label}</span>
            <strong>{Math.round(item.value)}%</strong>
          </div>

          <div className="match-progress-track">
            <div
              className="match-progress-fill"
              style={{
                width: `${Math.min(100, Math.max(0, item.value))}%`,
              }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

function SkillGroup({
  title,
  skills,
  type,
  emptyMessage,
}: {
  title: string;
  skills: string[];
  type: "matched" | "missing";
  emptyMessage: string;
}) {
  return (
    <div className="match-skill-group">
      <h4>{title}</h4>

      {skills.length > 0 ? (
        <div className="match-skill-list">
          {skills.map((skill) => (
            <span
              key={skill}
              className={`match-skill-tag ${type}`}
            >
              {skill}
            </span>
          ))}
        </div>
      ) : (
        <p className="match-empty-text">{emptyMessage}</p>
      )}
    </div>
  );
}

function CandidateMatchCard({
  match,
}: {
  match: CandidateMatch;
}) {
  const [expanded, setExpanded] = useState(false);

  return (
    <article className="candidate-match-card">
      <div className="candidate-match-header">
        <div className="candidate-match-identity">
          <div className="candidate-match-avatar">
            {match.candidate_name?.charAt(0)?.toUpperCase() || "C"}
          </div>

          <div>
            <h3>{match.candidate_name}</h3>
            <p>Candidate match analysis</p>
          </div>
        </div>

        <div
          className={`candidate-match-score ${getScoreClass(match.score)}`}
        >
          <strong>{Math.round(match.score)}%</strong>
          <span>Match</span>
        </div>
      </div>

      <div className="candidate-match-explanation">
        <p>{match.explanation}</p>
      </div>

      <div className="candidate-match-skills">
        <SkillGroup
          title="Matched required skills"
          skills={match.matched_required_skills}
          type="matched"
          emptyMessage="No required skills matched."
        />

        <SkillGroup
          title="Missing required skills"
          skills={match.missing_required_skills}
          type="missing"
          emptyMessage="No missing required skills."
        />

        <SkillGroup
          title="Matched preferred skills"
          skills={match.matched_preferred_skills}
          type="matched"
          emptyMessage="No preferred skills matched."
        />

        <SkillGroup
          title="Missing preferred skills"
          skills={match.missing_preferred_skills}
          type="missing"
          emptyMessage="No missing preferred skills."
        />
      </div>

      <button
        type="button"
        className="match-breakdown-toggle"
        onClick={() => setExpanded((previous) => !previous)}
      >
        {expanded ? "Hide score breakdown" : "View score breakdown"}
        <span>{expanded ? "−" : "+"}</span>
      </button>

      {expanded && (
        <ScoreBreakdown breakdown={match.score_breakdown} />
      )}
    </article>
  );
}

export default function JobCandidateMatching({
  jobId,
  jobTitle,
}: JobCandidateMatchingProps) {
  const [data, setData] = useState<JobMatchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleMatching = async () => {
    if (!jobId || loading) return;

    setLoading(true);
    setError("");
    setData(null);

    try {
      const result = await matchCandidatesToJob(jobId, 20);

      const sortedMatches = [...result.matches].sort(
        (a, b) => b.score - a.score,
      );

      setData({
        ...result,
        matches: sortedMatches,
      });
    } catch (err: unknown) {
      const message =
        typeof err === "object" &&
        err !== null &&
        "response" in err
          ? (
              err as {
                response?: {
                  data?: { detail?: string };
                };
              }
            ).response?.data?.detail
          : undefined;

      setError(
        message || "Unable to generate candidate matches. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="job-ai-matching">
      <div className="job-ai-matching-header">
        <div>
          <span className="ai-matching-label">AI RECRUITMENT</span>
          <h2>AI Candidate Matching</h2>
          <p>
            {jobTitle
              ? `Find candidates best suited for ${jobTitle}.`
              : "Find candidates best suited for this job."}
          </p>
        </div>

        <button
          type="button"
          className="ai-matching-button"
          onClick={handleMatching}
          disabled={loading}
        >
          {loading
            ? "Analyzing candidates..."
            : data
              ? "Refresh matches"
              : "Find matching candidates"}
        </button>
      </div>

      {loading && (
        <div className="ai-matching-state">
          <div className="ai-matching-spinner" />
          <h3>Analyzing candidate resumes</h3>
          <p>
            Evaluating required skills, preferred skills, job relevance,
            and experience evidence.
          </p>
        </div>
      )}

      {error && (
        <div className="ai-matching-error">
          {error}
        </div>
      )}

      {data && !loading && (
        <>
          <div className="ai-matching-summary">
            <div>
              <strong>{data.total_candidates}</strong>
              <span>Candidates analyzed</span>
            </div>

            <div>
              <strong>{data.matches.length}</strong>
              <span>Matches returned</span>
            </div>
          </div>

          {data.matches.length > 0 ? (
            <div className="candidate-match-list">
              {data.matches.map((match) => (
                <CandidateMatchCard
                  key={match.candidate_id}
                  match={match}
                />
              ))}
            </div>
          ) : (
            <div className="ai-matching-state">
              <h3>No matching candidates found</h3>
              <p>
                Add candidates and upload their resumes to generate matches.
              </p>
            </div>
          )}
        </>
      )}

      {!data && !loading && !error && (
        <div className="ai-matching-placeholder">
          <h3>Discover your best candidates</h3>
          <p>
            Run AI matching to evaluate candidates against this job's
            requirements.
          </p>
        </div>
      )}
    </section>
  );
}