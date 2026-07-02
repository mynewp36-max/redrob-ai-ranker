import React from 'react';
import { RunSummaryResponse } from '../api/client';

interface AnalyticsProps {
  summary: RunSummaryResponse | null;
}

// ── Inline SVG bar chart ────────────────────────────────────────────────────
interface BarChartProps {
  data: { label: string; value: number; color: string }[];
  height?: number;
  maxValue?: number;
}
const BarChart: React.FC<BarChartProps> = ({ data, height = 140, maxValue }) => {
  if (data.length === 0) return null;
  const max = maxValue ?? Math.max(...data.map((d) => d.value), 1);
  const barWidth = Math.floor(100 / data.length);
  const gap = 2;

  return (
    <svg
      viewBox={`0 0 100 ${height}`}
      preserveAspectRatio="none"
      style={{ width: '100%', height: `${height}px`, display: 'block', overflow: 'visible' }}
    >
      {data.map((d, i) => {
        const barH = max > 0 ? (d.value / max) * (height - 20) : 0;
        const x = i * barWidth + gap / 2;
        const w = barWidth - gap;
        const y = height - 20 - barH;
        return (
          <g key={d.label}>
            <rect x={x} y={y} width={w} height={barH} rx="1.5" fill={d.color} opacity="0.85" />
            {/* count label inside/above bar */}
            {barH > 10 && (
              <text
                x={x + w / 2}
                y={y + 10}
                textAnchor="middle"
                fontSize="5"
                fill="#fff"
                fontWeight="bold"
              >
                {d.value}
              </text>
            )}
            {/* x-axis label */}
            <text
              x={x + w / 2}
              y={height - 5}
              textAnchor="middle"
              fontSize="4.5"
              fill="rgba(255,255,255,0.45)"
            >
              {d.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
};

// ── Inline SVG line chart (rank vs score) ───────────────────────────────────
interface LineChartProps {
  points: number[];   // score per rank index (already sorted desc)
  height?: number;
  color?: string;
}
const LineChart: React.FC<LineChartProps> = ({ points, height = 120, color = '#8B5CF6' }) => {
  if (points.length < 2) return null;
  const max = Math.max(...points, 1);
  const min = Math.min(...points, 0);
  const range = max - min || 1;
  const padY = 10;
  const usableH = height - padY * 2;
  const w = 100;

  const toX = (i: number) => (i / (points.length - 1)) * w;
  const toY = (v: number) => padY + usableH - ((v - min) / range) * usableH;

  const polyline = points.map((v, i) => `${toX(i)},${toY(v)}`).join(' ');

  // fill gradient under the line
  const areaPath = [
    `M${toX(0)},${toY(points[0])}`,
    ...points.slice(1).map((v, i) => `L${toX(i + 1)},${toY(v)}`),
    `L${toX(points.length - 1)},${height}`,
    `L${toX(0)},${height}`,
    'Z',
  ].join(' ');

  return (
    <svg
      viewBox={`0 0 100 ${height}`}
      preserveAspectRatio="none"
      style={{ width: '100%', height: `${height}px`, display: 'block' }}
    >
      <defs>
        <linearGradient id="lgArea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.3" />
          <stop offset="100%" stopColor={color} stopOpacity="0.0" />
        </linearGradient>
      </defs>
      <path d={areaPath} fill="url(#lgArea)" />
      <polyline points={polyline} fill="none" stroke={color} strokeWidth="1.2" strokeLinejoin="round" />
      {/* avg line */}
      {(() => {
        const avg = points.reduce((a, b) => a + b, 0) / points.length;
        const avgY = toY(avg);
        return (
          <>
            <line x1="0" y1={avgY} x2="100" y2={avgY} stroke="rgba(255,255,255,0.2)" strokeWidth="0.5" strokeDasharray="2,2" />
            <text x="1" y={avgY - 1.5} fontSize="4" fill="rgba(255,255,255,0.35)">avg</text>
          </>
        );
      })()}
    </svg>
  );
};

// ── Analytics page ──────────────────────────────────────────────────────────
export const Analytics: React.FC<AnalyticsProps> = ({ summary }) => {
  if (!summary || !summary.rankedCandidates || summary.rankedCandidates.length === 0) {
    return (
      <div className="workspace" style={{ gridTemplateColumns: '1fr' }}>
        <div className="workspace-left" style={{ gap: 'var(--spacing-md)' }}>
          <div className="card-glass" style={{ textAlign: 'center', padding: '60px 20px', borderStyle: 'dashed' }}>
            <div style={{ fontSize: '36px', marginBottom: '12px' }}>📊</div>
            <div style={{ fontSize: '14px', color: 'var(--text-color-muted)', fontWeight: 'bold' }}>
              No analytics available.
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-color-disabled)', marginTop: '6px' }}>
              Run a pipeline from the Dashboard to generate analytics.
            </div>
          </div>
        </div>
      </div>
    );
  }

  const total = summary.processedCandidates;

  const peakScore = summary.peakScore;
  const averageScore = summary.averageScore;
  const peakCandidate = summary.rankedCandidates[0]?.candidate_id || 'N/A';

  // Score tier counts
  const excellent = summary.tierDistribution.excellent;
  const good = summary.tierDistribution.good;
  const fair = summary.tierDistribution.fair;
  const disqualified = summary.tierDistribution.disqualified;

  // Penalty signals
  const withCareerGap = summary.penaltyDistribution.careerGapsDetected;
  const withMissingSkills = summary.penaltyDistribution.missingCoreSkills;
  const belowThreshold = summary.penaltyDistribution.belowScoreThreshold;

  // Bonus signals
  const activeJobSeekers = summary.bonusDistribution.activeJobSeekers;
  const withMatchedSkills = summary.bonusDistribution.matchedMandatorySkills;
  const seniorCandidates = summary.bonusDistribution.seniorCandidates;

  const pct = (n: number) => total > 0 ? Math.round((n / total) * 100) : 0;

  // Score histogram buckets (10-point bands)
  const buckets = summary.histogram.map((count, i) => {
    const lo = i * 10;
    return {
      label: `${lo}`,
      value: count,
      color: lo >= 80 ? '#10b981' : lo >= 60 ? '#06b6d4' : lo >= 40 ? '#f59e0b' : '#ef4444',
    };
  });

  const rankScores = summary.rankedCandidates.map((r) => r.score);
  const minScore = rankScores.length > 0 ? Math.min(...rankScores) : 0.0;

  return (
    <div className="workspace" style={{ gridTemplateColumns: '1fr' }}>
      <div className="workspace-left" style={{ gap: 'var(--spacing-md)' }}>

        {/* KPI Row */}
        <div className="kpi-row">
          <div className="card-glass kpi-card kpi-card-purple">
            <div className="kpi-info">
              <div className="kpi-label">Peak Score</div>
              <div className="kpi-value">{peakScore.toFixed(2)}</div>
              <div className="kpi-subtext">{peakCandidate}</div>
            </div>
          </div>
          <div className="card-glass kpi-card kpi-card-green">
            <div className="kpi-info">
              <div className="kpi-label">Average Score</div>
              <div className="kpi-value">{averageScore.toFixed(2)}</div>
              <div className="kpi-subtext">System mean</div>
            </div>
          </div>
          <div className="card-glass kpi-card kpi-card-blue">
            <div className="kpi-info">
              <div className="kpi-label">Total Evaluated</div>
              <div className="kpi-value">{total.toLocaleString()}</div>
              <div className="kpi-subtext">Current run</div>
            </div>
          </div>
        </div>

        {/* Charts row */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--spacing-md)' }}>

          {/* Score Distribution Histogram */}
          <div className="card-glass" style={{ padding: 'var(--spacing-lg)' }}>
            <h3 style={{ marginBottom: 'var(--spacing-sm)', fontSize: 'var(--font-size-sm)' }}>
              Score Distribution
            </h3>
            <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-muted)', marginBottom: 'var(--spacing-sm)' }}>
              Candidates per 10-point score band
            </p>
            <BarChart data={buckets} height={150} />
          </div>

          {/* Rank vs Score Line Chart */}
          <div className="card-glass" style={{ padding: 'var(--spacing-lg)' }}>
            <h3 style={{ marginBottom: 'var(--spacing-sm)', fontSize: 'var(--font-size-sm)' }}>
              Rank vs Score
            </h3>
            <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-muted)', marginBottom: 'var(--spacing-sm)' }}>
              Score curve across ranked candidates
            </p>
            {rankScores.length >= 2 ? (
              <LineChart points={rankScores} height={150} color="#8B5CF6" />
            ) : (
              <div style={{ height: '150px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-color-muted)', fontSize: 'var(--font-size-xs)' }}>
                Need at least 2 candidates to render curve.
              </div>
            )}
            <div style={{ display: 'flex', gap: 'var(--spacing-lg)', marginTop: '6px', fontSize: 'var(--font-size-xs)', color: 'var(--text-color-muted)' }}>
              <span>Min: <strong style={{ color: 'var(--text-color-secondary)' }}>{minScore.toFixed(2)}</strong></span>
              <span>Max: <strong style={{ color: 'var(--text-color-secondary)' }}>{peakScore.toFixed(2)}</strong></span>
              <span>Avg: <strong style={{ color: 'var(--text-color-secondary)' }}>{averageScore.toFixed(2)}</strong></span>
            </div>
          </div>
        </div>

        {/* Score Tier Breakdown */}
        <div className="card-glass" style={{ padding: 'var(--spacing-lg)' }}>
          <h3 style={{ marginBottom: 'var(--spacing-md)' }}>Score Tier Distribution</h3>

          {/* Tier bar chart */}
          <div style={{ marginBottom: 'var(--spacing-md)' }}>
            <BarChart
              data={[
                { label: '≥80', value: excellent,    color: '#10b981' },
                { label: '65–79', value: good,       color: '#06b6d4' },
                { label: '50–64', value: fair,       color: '#f59e0b' },
                { label: '<50',   value: disqualified, color: '#ef4444' },
              ]}
              height={100}
            />
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-sm)' }}>
            {[
              { label: 'Excellent (≥80)',       count: excellent,    color: '#10b981' },
              { label: 'Good (65–79)',           count: good,         color: '#06b6d4' },
              { label: 'Fair (50–64)',           count: fair,         color: '#f59e0b' },
              { label: 'Below Threshold (<50)', count: disqualified, color: '#ef4444' },
            ].map((item) => (
              <div key={item.label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--font-size-xs)', marginBottom: '2px' }}>
                  <span>{item.label}</span>
                  <span style={{ color: item.color, fontWeight: 'bold' }}>{item.count} ({pct(item.count)}%)</span>
                </div>
                <div style={{ height: '4px', background: 'var(--border-color-medium)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
                  <div style={{ height: '100%', background: item.color, width: `${pct(item.count)}%`, borderRadius: 'var(--radius-full)' }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Penalty & Bonus Signal Distribution */}
        <div className="card-glass" style={{ padding: 'var(--spacing-lg)' }}>
          <h3 style={{ marginBottom: 'var(--spacing-md)' }}>Penalty &amp; Bonus Signal Distribution</h3>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--spacing-lg)' }}>
            <div>
              <span style={{ fontSize: 'var(--font-size-xs)', fontWeight: 'var(--font-weight-bold)', color: 'var(--text-color-muted)' }}>🔴 PENALTY METRIC TRACKS</span>
              <div style={{ margin: 'var(--spacing-sm) 0' }}>
                <BarChart
                  data={[
                    { label: 'Skills', value: withMissingSkills, color: '#ef4444' },
                    { label: 'Gaps',   value: withCareerGap,     color: '#ef4444' },
                    { label: 'Below',  value: belowThreshold,    color: '#ef4444' },
                  ]}
                  height={80}
                />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-sm)' }}>
                {[
                  { label: 'Missing Core Skills',  count: withMissingSkills },
                  { label: 'Career Gaps Detected', count: withCareerGap },
                  { label: 'Below Score Threshold',count: belowThreshold },
                ].map((item) => (
                  <div key={item.label}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--font-size-xs)', marginBottom: '2px' }}>
                      <span>{item.label}</span>
                      <span style={{ color: 'var(--color-danger)', fontWeight: 'bold' }}>{item.count} ({pct(item.count)}%)</span>
                    </div>
                    <div style={{ height: '4px', background: 'var(--border-color-medium)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
                      <div style={{ height: '100%', background: 'var(--color-danger)', width: `${pct(item.count)}%`, borderRadius: 'var(--radius-full)' }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <span style={{ fontSize: 'var(--font-size-xs)', fontWeight: 'var(--font-weight-bold)', color: 'var(--text-color-muted)' }}>🟢 BONUS METRIC TRACKS</span>
              <div style={{ margin: 'var(--spacing-sm) 0' }}>
                <BarChart
                  data={[
                    { label: 'Active', value: activeJobSeekers,  color: '#10b981' },
                    { label: 'Skills', value: withMatchedSkills, color: '#10b981' },
                    { label: 'Senior', value: seniorCandidates,  color: '#10b981' },
                  ]}
                  height={80}
                />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-sm)' }}>
                {[
                  { label: 'Active Job Seekers',        count: activeJobSeekers },
                  { label: 'Matched Mandatory Skills',  count: withMatchedSkills },
                  { label: 'Senior (≥5 yrs exp)',       count: seniorCandidates },
                ].map((item) => (
                  <div key={item.label}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--font-size-xs)', marginBottom: '2px' }}>
                      <span>{item.label}</span>
                      <span style={{ color: 'var(--color-success)', fontWeight: 'bold' }}>{item.count} ({pct(item.count)}%)</span>
                    </div>
                    <div style={{ height: '4px', background: 'var(--border-color-medium)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
                      <div style={{ height: '100%', background: 'var(--color-success)', width: `${pct(item.count)}%`, borderRadius: 'var(--radius-full)' }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
export default Analytics;
