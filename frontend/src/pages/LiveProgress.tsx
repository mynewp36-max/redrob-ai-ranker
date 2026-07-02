import React from 'react';
import { ProgressCard, PipelineStage } from '../components/ProgressCard';
import { RunSummaryResponse } from '../api/client';

interface LiveProgressProps {
  summary: RunSummaryResponse | null;
}

export const LiveProgress: React.FC<LiveProgressProps> = ({ summary }) => {
  const logContainerRef = React.useRef<HTMLDivElement>(null);

  React.useEffect(() => {
    if (logContainerRef.current) {
      logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
    }
  }, [summary?.logs]);

  if (!summary) return null;

  const currentTotal = summary.totalCandidates || 0;
  const currentProcessed = summary.validCandidates || 0;
  
  const getPipelineStages = (): PipelineStage[] => {
    const stage = summary.stage || 'Validation';
    const status = summary.status || 'queued';
    
    const getStageStatus = (stageName: string): 'complete' | 'active' | 'pending' => {
      if (status === 'complete') return 'complete';
      if (status === 'failed') return 'pending';
      
      const stagesOrder = ['Validation', 'Feature Engineering', 'Semantic Match', 'Ranking', 'Export'];
      const currentIndex = stagesOrder.indexOf(stage);
      const targetIndex = stagesOrder.indexOf(stageName);
      
      if (targetIndex < currentIndex) return 'complete';
      if (targetIndex === currentIndex) return 'active';
      return 'pending';
    };

    return [
      { name: 'Validation', count: currentTotal.toLocaleString(), status: getStageStatus('Validation'), icon: '✓' },
      { name: 'Feature Eng.', count: currentTotal.toLocaleString(), status: getStageStatus('Feature Engineering'), icon: '✓' },
      { name: 'Semantic Match', count: currentProcessed.toLocaleString(), status: getStageStatus('Semantic Match'), icon: '✓' },
      { name: 'Ranking', count: `Top ${summary.topK}`, status: getStageStatus('Ranking'), icon: '🏆' },
      { name: 'Export', count: status === 'complete' ? 'Complete' : 'Pending', status: getStageStatus('Export'), icon: '📄' }
    ];
  };

  return (
    <div className="workspace" style={{ gridTemplateColumns: '1fr', overflowY: 'auto' }}>
      <div className="workspace-left" style={{ gap: 'var(--spacing-lg)', overflowY: 'visible', minHeight: 'auto' }}>
        <div className="card-glass" style={{ padding: 'var(--spacing-xl)' }}>
          <h2 style={{ marginBottom: 'var(--spacing-sm)' }}>Pipeline Live Monitor</h2>
          <p style={{ color: 'var(--text-color-muted)', marginBottom: 'var(--spacing-xl)', fontSize: 'var(--font-size-sm)' }}>
            Real-time streaming parsing throughput and validation performance statistics.
          </p>

          <ProgressCard
            progressPct={summary.progress}
            processedCount={summary.validCandidates}
            totalCount={summary.totalCandidates}
            stages={getPipelineStages()}
            timeLeft={summary.eta}
          />

          <div style={{ marginTop: 'var(--spacing-lg)' }}>
            <span style={{ fontSize: 'var(--font-size-xxs)', fontWeight: 'var(--font-weight-bold)', color: 'var(--text-color-muted)', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
              Execution Logs Feed
            </span>
            <div 
              ref={logContainerRef}
              style={{
                marginTop: 'var(--spacing-xs)',
                padding: 'var(--spacing-md)',
                background: 'rgba(0, 0, 0, 0.3)',
                border: '1px solid var(--border-color-medium)',
                borderRadius: 'var(--radius-md)',
                fontFamily: 'monospace',
                fontSize: 'var(--font-size-xs)',
                color: 'var(--text-color-secondary)',
                minHeight: '80px',
                overflowY: 'auto'
              }}
            >
              {summary.logs && summary.logs.length > 0 ? (
                summary.logs.map((log, idx) => (
                  <div key={idx} style={{ marginBottom: '4px' }}>⚙ • {log}</div>
                ))
              ) : (
                <div>⚙ • Initializing...</div>
              )}
            </div>
          </div>
        </div>

        <div className="kpi-row">
          <div className="card-glass kpi-card kpi-card-purple">
            <div className="kpi-info">
              <div className="kpi-label">Throughput Speed</div>
              <div className="kpi-value">{summary.throughput.toFixed(0)} c/s</div>
              <div className="kpi-subtext">Candidates / sec</div>
            </div>
          </div>
          <div className="card-glass kpi-card kpi-card-green">
            <div className="kpi-info">
              <div className="kpi-label">Memory Utilization</div>
              <div className="kpi-value">{summary.peakMemory.toFixed(2)} MB</div>
              <div className="kpi-subtext">Peak memory usage</div>
            </div>
          </div>
          <div className="card-glass kpi-card kpi-card-blue">
            <div className="kpi-info">
              <div className="kpi-label">Elapsed Time</div>
              <div className="kpi-value">{summary.runtime.toFixed(1)}s</div>
              <div className="kpi-subtext">Runtime counter</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
export default LiveProgress;
