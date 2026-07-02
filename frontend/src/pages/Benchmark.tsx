import React from 'react';

interface BenchmarkProps {
  speed?: number;
  elapsed?: number;
  memory?: number;
}

export const Benchmark: React.FC<BenchmarkProps> = ({
  speed = 186.8,
  elapsed = 6.43,
  memory = 13.59
}) => {
  const history = [
    { timestamp: '14:43:26', dataset: 'candidates.jsonl', topK: 100, elapsed: '6.43s', memory: '13.59 MB', throughput: '186.8 c/s' },
    { timestamp: '13:56:24', dataset: 'candidates.jsonl', topK: 50, elapsed: '4.82s', memory: '11.20 MB', throughput: '207.4 c/s' },
    { timestamp: '11:12:05', dataset: 'sample_candidates.json', topK: 100, elapsed: '0.45s', memory: '2.50 MB', throughput: '222.2 c/s' }
  ];

  return (
    <div className="workspace" style={{ gridTemplateColumns: '1fr' }}>
      <div className="workspace-left" style={{ gap: 'var(--spacing-md)' }}>
        <h3 style={{ marginBottom: 'var(--spacing-md)' }}>Execution Speed &amp; Latency Benchmark</h3>

        <div className="kpi-row">
          <div className="card-glass kpi-card kpi-card-purple">
            <div className="kpi-info">
              <div className="kpi-label">Throughput Speed</div>
              <div className="kpi-value">{speed.toFixed(1)} c/s</div>
              <div className="kpi-subtext">Intake parsed / sec</div>
            </div>
          </div>
          <div className="card-glass kpi-card kpi-card-green">
            <div className="kpi-info">
              <div className="kpi-label">Runtime Latency</div>
              <div className="kpi-value">{elapsed.toFixed(2)}s</div>
              <div className="kpi-subtext">Total time elapsed</div>
            </div>
          </div>
          <div className="card-glass kpi-card kpi-card-blue">
            <div className="kpi-info">
              <div className="kpi-label">Memory Utilization</div>
              <div className="kpi-value">{memory.toFixed(2)} MB</div>
              <div className="kpi-subtext">Peak memory usage</div>
            </div>
          </div>
        </div>

        <div className="card-glass" style={{ padding: 'var(--spacing-lg)' }}>
          <h4 style={{ marginBottom: 'var(--spacing-md)', fontSize: 'var(--font-size-md)' }}>Session Benchmark History</h4>
          
          <div className="tc-tbl-wrapper">
            <table className="tc-tbl">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Dataset</th>
                  <th>Top K</th>
                  <th>Elapsed</th>
                  <th>Memory</th>
                  <th>Throughput</th>
                </tr>
              </thead>
              <tbody>
                {history.map((run, idx) => (
                  <tr key={idx}>
                    <td>{run.timestamp}</td>
                    <td>{run.dataset}</td>
                    <td>{run.topK}</td>
                    <td style={{ color: 'var(--color-success)', fontWeight: 'bold' }}>{run.elapsed}</td>
                    <td>{run.memory}</td>
                    <td style={{ color: 'var(--color-purple)', fontWeight: 'bold' }}>{run.throughput}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
