import React from 'react';

export interface CandidateRow {
  rank: number;
  candidate_id: string;
  score: number;
  confidence: number;
  is_qualified: boolean;
  status: string;
  // Reasoning
  reasoning: string;
  strengths_explanation: string;
  gaps_explanation: string;
  // Skills
  matched_mandatory_skills: string[];
  matched_preferred_skills: string[];
  missing_mandatory_skills: string[];
  strongest_matching_requirement: string;
  top_missing_requirement: string;
  // Experience
  total_years_experience: number;
  has_career_gap: boolean;
  is_actively_looking: boolean;
}

interface CandidateTableProps {
  title?: string;
  rows: CandidateRow[];
  onSelectRow?: (row: CandidateRow) => void;
  selectedId?: string;
  onViewAll?: () => void;
}

export const CandidateTable: React.FC<CandidateTableProps> = ({
  title = 'Recent Top Candidates',
  rows,
  onSelectRow,
  selectedId,
  onViewAll
}) => {
  const getRankClass = (rank: number) => {
    if (rank === 1) return 'rank-gold';
    if (rank === 2) return 'rank-silver';
    if (rank === 3) return 'rank-bronze';
    return 'rank-other';
  };

  const na = (v: string | number | undefined | null) =>
    v === null || v === undefined || v === '' ? 'N/A' : String(v);

  return (
    <div className="card-glass table-card">
      <div className="tc-hdr">
        <div className="tc-title">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#8B5CF6" strokeWidth="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="16" y1="13" x2="8" y2="13"/>
            <line x1="16" y1="17" x2="8" y2="17"/>
            <polyline points="10 9 9 9 8 9"/>
          </svg>
          {title}
        </div>
        {onViewAll && (
          <button className="btn-outline" onClick={onViewAll} style={{ borderRadius: '20px', padding: '4px 12px', fontSize: '11px', height: 'auto' }}>
            View All Results →
          </button>
        )}
      </div>
      
      <div className="tc-tbl-wrapper">
        <table className="tc-tbl">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Candidate ID</th>
              <th>Score</th>
              <th>Confidence</th>
              <th>Exp (yrs)</th>
              <th>Status</th>
              <th>Top Matched Skills</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => {
              const isSelected = selectedId === row.candidate_id;
              const topSkills = [
                ...row.matched_mandatory_skills,
                ...row.matched_preferred_skills,
              ].slice(0, 3);
              return (
                <tr
                  key={row.candidate_id}
                  onClick={() => onSelectRow && onSelectRow(row)}
                  style={{ cursor: onSelectRow ? 'pointer' : 'default', background: isSelected ? 'rgba(255, 255, 255, 0.02)' : 'transparent' }}
                >
                  <td>
                    <span className={`tc-rank ${getRankClass(row.rank)}`}>
                      {row.rank}
                    </span>
                  </td>
                  <td>
                    <span className="tc-cand-id">{row.candidate_id}</span>
                  </td>
                  <td>
                    <span className={`tc-score score-${row.score >= 80 ? 'green' : row.score >= 65 ? 'blue' : row.score >= 50 ? 'amber' : 'red'}`}>
                      {row.score.toFixed(2)}
                    </span>
                  </td>
                  <td>
                    <div className="tc-conf-wrap">
                      <div className="tc-conf-bar">
                        <div className="tc-conf-fill" style={{ width: `${row.confidence}%` }} />
                      </div>
                      <span>{row.confidence}%</span>
                    </div>
                  </td>
                  <td>
                    <span style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-secondary)' }}>
                      {row.total_years_experience > 0 ? row.total_years_experience.toFixed(1) : na(null)}
                    </span>
                  </td>
                  <td>
                    <div className="tc-status">
                      <span className="tc-status-dot" />
                      {row.is_qualified ? 'Qualified' : 'Review'}
                    </div>
                  </td>
                  <td>
                    <div className="tc-tags">
                      {topSkills.length > 0
                        ? topSkills.map((tag) => (
                            <span className="tc-tag" key={tag}>{tag}</span>
                          ))
                        : <span style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-disabled)' }}>N/A</span>
                      }
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
