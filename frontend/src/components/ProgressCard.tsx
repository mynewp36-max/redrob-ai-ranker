import React from 'react';

export interface PipelineStage {
  name: string;
  count: string;
  status: 'complete' | 'active' | 'pending';
  icon: string | React.ReactNode;
}

interface ProgressCardProps {
  title?: string;
  progressPct: number;
  processedCount: number;
  totalCount: number;
  timeLeft?: string;
  stages: PipelineStage[];
}

export const ProgressCard: React.FC<ProgressCardProps> = ({
  title = 'Pipeline Progress',
  progressPct,
  processedCount,
  totalCount,
  timeLeft = '00:32',
  stages
}) => {
  return (
    <div className="card-glass pipeline-card">
      <div className="plc-hdr">
        <div className="plc-title">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#8B5CF6" strokeWidth="2">
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
            <line x1="9" y1="9" x2="15" y2="9"/>
            <line x1="9" y1="13" x2="15" y2="13"/>
            <line x1="9" y1="17" x2="13" y2="17"/>
          </svg>
          {title}
        </div>
        <div className="plc-pct">{progressPct.toFixed(1)}%</div>
      </div>
      
      <div className="plc-bar-track">
        <div className="plc-bar-fill" style={{ width: `${progressPct}%` }} />
      </div>
      
      <div className="plc-footer">
        <span>
          <span>{processedCount.toLocaleString()}</span> / <span>{totalCount.toLocaleString()}</span> candidates processed
        </span>
        <span>Estimated time left: <span>{timeLeft}</span></span>
      </div>
      
      <div className="plc-steps">
        <div className="plc-line" />
        {stages.map((stage, idx) => {
          let circleClass = 'plc-circle-grey';
          if (stage.status === 'complete') circleClass = 'plc-circle-green';
          else if (stage.status === 'active') circleClass = 'plc-circle-purple';
          else if (idx === 3 && stage.status === 'pending') circleClass = 'plc-circle-orange'; // Trophy node matching color

          return (
            <div className="plc-step" key={stage.name}>
              <div className={`plc-circle ${circleClass}`}>
                {stage.icon}
              </div>
              <div className="plc-step-name">{stage.name}</div>
              <div className="plc-step-sub">{stage.count}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
