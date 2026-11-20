export interface MatchScoreBreakdown {
  required_skills: number;
  preferred_skills: number;
  technical_skills: number;
  job_relevance: number;
  experience_evidence: number;
}

export interface CandidateMatch {
  candidate_id: string;
  candidate_name: string;
  score: number;

  matched_skills: string[];
  missing_skills: string[];

  matched_required_skills: string[];
  missing_required_skills: string[];

  matched_preferred_skills: string[];
  missing_preferred_skills: string[];

  explanation: string;
  score_breakdown: MatchScoreBreakdown;
}

export interface JobMatchResponse {
  job_id: string;
  total_candidates: number;
  matches: CandidateMatch[];
}