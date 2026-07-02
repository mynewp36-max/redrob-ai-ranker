export const BASE_URL = 'http://127.0.0.1:8000'; // Direct backend connection

export interface JobStatusResponse {
  status: 'queued' | 'running' | 'complete' | 'failed';
  processed: number;
  total: number;
  progress: number;
  speed: number;
  memory: number;
  elapsed: number;
  eta: string;
  stage: string;
  logs: string[];
  error?: string;
}

export interface CandidateResult {
  rank: number;
  candidate_id: string;
  score: number;
  reasoning: string;
  // Ranking fields
  confidence: number;           // 0-100, derived from confidence_score * 100
  is_qualified: boolean;
  // Explanation sentences (separate)
  strengths_explanation: string;
  gaps_explanation: string;
  // Evidence fields
  total_years_experience: number;
  matched_mandatory_skills: string[];
  matched_preferred_skills: string[];
  missing_mandatory_skills: string[];
  has_career_gap: boolean;
  is_actively_looking: boolean;
  strongest_matching_requirement: string;
  top_missing_requirement: string;
}

export interface RunSummaryResponse {
  runId: string;
  status: 'queued' | 'running' | 'complete' | 'failed';
  progress: number;
  stage: string;
  logs: string[];
  eta: string;
  startedAt: string;
  finishedAt: string;
  totalCandidates: number;
  processedCandidates: number;
  validCandidates: number;
  invalidCandidates: number;
  topK: number;
  peakScore: number;
  averageScore: number;
  runtime: number;
  peakMemory: number;
  throughput: number;
  rankedCandidates: CandidateResult[];
  exportedCandidates: number;
  histogram: number[];
  tierDistribution: {
    excellent: number;
    good: number;
    fair: number;
    disqualified: number;
  };
  bonusDistribution: {
    activeJobSeekers: number;
    matchedMandatorySkills: number;
    seniorCandidates: number;
  };
  penaltyDistribution: {
    careerGapsDetected: number;
    missingCoreSkills: number;
    belowScoreThreshold: number;
  };
  error?: string;
}

export interface ResultsResponse {
  total: number;
  offset: number;
  limit: number;
  results: CandidateResult[];
}

export interface AnalyticsResponse {
  total_candidates: number;
  top_score: number;
  min_score: number;
  avg_score: number;
  excellent: number;
  good: number;
  fair: number;
  disqualified: number;
  score_distribution: number[];
}

export const api = {
  async uploadJd(file: File): Promise<{ filename: string; saved_path: string; size_bytes: string }> {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${BASE_URL}/upload/jd`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async uploadCandidates(file: File): Promise<{ filename: string; saved_path: string; size_bytes: string; line_count: string }> {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${BASE_URL}/upload/candidates`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async runPipeline(candidatesPath: string, jdPath: string, topK: number): Promise<{ job_id: string }> {
    const formData = new FormData();
    formData.append('candidates_path', candidatesPath);
    formData.append('jd_path', jdPath);
    formData.append('top_k', String(topK));
    const res = await fetch(`${BASE_URL}/pipeline/run`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async getJobStatus(jobId: string, signal?: AbortSignal): Promise<JobStatusResponse> {
    const res = await fetch(`${BASE_URL}/pipeline/status/${jobId}`, { signal });
    if (!res.ok) {
      if (res.status === 404) throw new Error('404');
      throw new Error(await res.text());
    }
    return res.json();
  },

  async getResults(jobId: string, limit = 1000, offset = 0): Promise<ResultsResponse> {
    const res = await fetch(`${BASE_URL}/results/${jobId}?limit=${limit}&offset=${offset}`);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async getAnalytics(jobId: string): Promise<AnalyticsResponse> {
    const res = await fetch(`${BASE_URL}/results/${jobId}/analytics`);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async getLatestRunSummary(): Promise<RunSummaryResponse | null> {
    const res = await fetch(`${BASE_URL}/pipeline/run-summary/latest`);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async getRunSummary(jobId: string): Promise<RunSummaryResponse> {
    const res = await fetch(`${BASE_URL}/pipeline/run-summary/${jobId}`);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  async downloadResults(jobId: string): Promise<void> {
    const res = await fetch(`${BASE_URL}/results/${jobId}/download`);
    if (!res.ok) throw new Error(await res.text());
    
    let filename = 'final_submission.csv';
    const disposition = res.headers.get('Content-Disposition');
    if (disposition && disposition.indexOf('attachment') !== -1) {
      const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
      const matches = filenameRegex.exec(disposition);
      if (matches != null && matches[1]) {
        filename = matches[1].replace(/['"]/g, '');
      }
    }
    
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    a.remove();
  }
};
