import React, { useState } from 'react';
import { CandidateTable, CandidateRow } from '../components/CandidateTable';

interface CandidatesProps {
  rows: CandidateRow[];
}

const na = (v: string | number | boolean | undefined | null) => {
  if (v === null || v === undefined || v === '') return 'N/A';
  if (typeof v === 'boolean') return v ? 'Yes' : 'No';
  return String(v);
};

const SkillList: React.FC<{ items: string[]; color?: string }> = ({ items, color = 'var(--color-success)' }) => (
  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '4px' }}>
    {items.length > 0
      ? items.map((s) => (
          <span
            key={s}
            className="tc-tag"
            style={{ background: `${color}18`, color, border: `1px solid ${color}33`, fontSize: '10px' }}
          >
            {s}
          </span>
        ))
      : <span style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-disabled)' }}>N/A</span>}
  </div>
);

export const Candidates: React.FC<CandidatesProps> = ({ rows }) => {
  const [selectedCandidate, setSelectedCandidate] = useState<CandidateRow | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  const filteredRows = rows.filter((r) => {
    const q = searchTerm.toLowerCase();
    return (
      r.candidate_id.toLowerCase().includes(q) ||
      r.reasoning.toLowerCase().includes(q) ||
      r.strengths_explanation.toLowerCase().includes(q) ||
      [...r.matched_mandatory_skills, ...r.matched_preferred_skills].some((s) =>
        s.toLowerCase().includes(q)
      ) ||
      String(r.total_years_experience).includes(q)
    );
  });

  // ── No results yet ────────────────────────────────────────────────────────
  if (rows.length === 0) {
    return (
      <div className="workspace">
        <div className="workspace-left">
          <div className="card-glass" style={{ textAlign: 'center', padding: '60px 20px', borderStyle: 'dashed' }}>
            <div style={{ fontSize: '36px', marginBottom: '12px' }}>🚀</div>
            <div style={{ fontSize: '14px', color: 'var(--text-color-muted)', fontWeight: 'bold' }}>
              No pipeline results available yet.
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-color-disabled)', marginTop: '6px' }}>
              Run a pipeline from the Dashboard to populate candidates here.
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="workspace">
      <div className="workspace-left">
        {/* Search bar */}
        <div style={{ marginBottom: 'var(--spacing-md)', width: '100%' }}>
          <input
            type="text"
            placeholder="🔍 Search by ID, skill, experience, or reasoning..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              padding: '12px var(--spacing-md)',
              background: 'rgba(255, 255, 255, 0.02)',
              border: '1px solid var(--border-color-medium)',
              borderRadius: 'var(--radius-md)',
              color: 'var(--text-color-primary)',
              outline: 'none',
              fontSize: 'var(--font-size-sm)',
              transition: 'border-color var(--transition-fast)',
            }}
            onFocus={(e) => (e.target.style.borderColor = 'var(--color-purple)')}
            onBlur={(e) => (e.target.style.borderColor = 'var(--border-color-medium)')}
          />
        </div>

        <CandidateTable
          title={`All Candidates (${rows.length.toLocaleString()} total)`}
          rows={filteredRows}
          onSelectRow={setSelectedCandidate}
          selectedId={selectedCandidate?.candidate_id}
        />
      </div>

      {/* Detail panel */}
      <div className="workspace-right">
        {selectedCandidate ? (
          <div className="card-glass detail-box">
            {/* Header */}
            <div className="db-hdr">
              <div>
                <div className="db-title">{selectedCandidate.candidate_id}</div>
                <div className="db-tag-row">
                  <span className="tc-tag" style={{ background: 'var(--color-purple)', color: '#fff', border: 'none' }}>
                    Rank #{selectedCandidate.rank}
                  </span>
                </div>
              </div>
              <span
                className="tc-tag"
                style={{
                  background: selectedCandidate.is_qualified ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                  color: selectedCandidate.is_qualified ? 'var(--color-success)' : 'var(--color-danger)',
                  border: `1px solid ${selectedCandidate.is_qualified ? 'rgba(16,185,129,0.2)' : 'rgba(239,68,68,0.2)'}`,
                  padding: '4px 8px',
                  fontWeight: 'bold',
                }}
              >
                {selectedCandidate.is_qualified ? 'Qualified' : 'Review'}
              </span>
            </div>

            <hr className="db-divider" />

            {/* Score & Confidence */}
            <div className="db-metric-row">
              <span className="db-metric-lbl">Semantic Match Score</span>
              <span className="db-metric-val">{selectedCandidate.score.toFixed(2)}</span>
            </div>
            <div className="db-progress-bar">
              <div className="db-progress-fill" style={{ width: `${selectedCandidate.score}%` }} />
            </div>

            <div className="db-metric-row" style={{ marginTop: '8px' }}>
              <span className="db-metric-lbl">Confidence</span>
              <span className="db-metric-val">{selectedCandidate.confidence}%</span>
            </div>
            <div className="db-progress-bar">
              <div className="db-progress-fill" style={{ width: `${selectedCandidate.confidence}%`, background: 'linear-gradient(90deg,#06b6d4,#3b82f6)' }} />
            </div>

            <hr className="db-divider" />

            {/* Experience */}
            <div className="db-metric-row">
              <span className="db-metric-lbl">Total Experience</span>
              <span className="db-metric-val">
                {selectedCandidate.total_years_experience > 0
                  ? `${selectedCandidate.total_years_experience.toFixed(1)} yrs`
                  : 'N/A'}
              </span>
            </div>
            <div className="db-metric-row">
              <span className="db-metric-lbl">Career Gap</span>
              <span className="db-metric-val" style={{ color: selectedCandidate.has_career_gap ? 'var(--color-orange)' : 'var(--color-success)' }}>
                {selectedCandidate.has_career_gap ? 'Yes' : 'No'}
              </span>
            </div>
            <div className="db-metric-row">
              <span className="db-metric-lbl">Actively Looking</span>
              <span className="db-metric-val">{selectedCandidate.is_actively_looking ? 'Yes' : 'No'}</span>
            </div>

            <hr className="db-divider" />

            {/* Matched Skills */}
            <div className="db-section">
              <span className="db-section-lbl">Matched Mandatory Skills</span>
              <SkillList items={selectedCandidate.matched_mandatory_skills} color="var(--color-success)" />
            </div>

            <div className="db-section">
              <span className="db-section-lbl">Matched Preferred Skills</span>
              <SkillList items={selectedCandidate.matched_preferred_skills} color="#06b6d4" />
            </div>

            <div className="db-section">
              <span className="db-section-lbl">Missing Mandatory Skills</span>
              <SkillList items={selectedCandidate.missing_mandatory_skills} color="var(--color-danger)" />
            </div>

            <hr className="db-divider" />

            {/* Top requirements */}
            <div className="db-metric-row">
              <span className="db-metric-lbl">Strongest Match</span>
              <span className="db-metric-val" style={{ fontSize: 'var(--font-size-xs)', maxWidth: '60%', textAlign: 'right', wordBreak: 'break-word' }}>
                {na(selectedCandidate.strongest_matching_requirement)}
              </span>
            </div>
            <div className="db-metric-row">
              <span className="db-metric-lbl">Top Gap</span>
              <span className="db-metric-val" style={{ fontSize: 'var(--font-size-xs)', maxWidth: '60%', textAlign: 'right', wordBreak: 'break-word', color: 'var(--color-orange)' }}>
                {na(selectedCandidate.top_missing_requirement)}
              </span>
            </div>

            <hr className="db-divider" />

            {/* Strengths explanation */}
            <div className="db-section">
              <span className="db-section-lbl">Strengths</span>
              <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-secondary)', margin: '4px 0 0', lineHeight: '1.5' }}>
                {na(selectedCandidate.strengths_explanation)}
              </p>
            </div>

            {/* Gaps explanation */}
            {selectedCandidate.gaps_explanation && selectedCandidate.gaps_explanation !== 'N/A' && (
              <div className="db-section">
                <span className="db-section-lbl" style={{ color: 'var(--color-orange)' }}>Gaps &amp; Penalties</span>
                <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--color-orange)', margin: '4px 0 0', lineHeight: '1.5', opacity: 0.85 }}>
                  {selectedCandidate.gaps_explanation}
                </p>
              </div>
            )}
          </div>
        ) : (
          <div className="card-glass" style={{ textAlign: 'center', padding: '50px 20px', borderStyle: 'dashed' }}>
            <div style={{ fontSize: '32px', marginBottom: '10px' }}>👈</div>
            <div style={{ fontSize: '13px', color: 'var(--text-color-muted)', fontWeight: 'bold' }}>
              Select a candidate from the table to inspect details.
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
