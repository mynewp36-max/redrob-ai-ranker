import React from 'react';

interface ActionItem {
  page: string;
  label: string;
  icon: string;
  variant: 'purple' | 'blue' | 'orange' | 'green';
}

interface QuickActionsProps {
  title?: string;
  onPageChange: (page: string) => void;
}

const ACTIONS: ActionItem[] = [
  { page: 'Analytics', label: 'View\nAnalytics', icon: '📈', variant: 'purple' },
  { page: 'Architecture', label: 'Pipeline\nArchitecture', icon: '🔧', variant: 'blue' },
  { page: 'Benchmark', label: 'Performance\nBenchmark', icon: '⚡', variant: 'orange' },
  { page: 'Export', label: 'Export\nResults', icon: '💾', variant: 'green' }
];

export const QuickActions: React.FC<QuickActionsProps> = ({
  title = 'Quick Actions',
  onPageChange
}) => {
  return (
    <div className="card-glass actions-card">
      <div className="ac-hdr">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#8B5CF6" strokeWidth="2">
          <polygon points="12 2 2 7 12 12 22 7 12 2V2z"/>
          <polyline points="2 17 12 22 22 17"/>
          <polyline points="2 12 12 17 22 12"/>
        </svg>
        {title}
      </div>
      
      <div className="ac-grid">
        {ACTIONS.map((act) => (
          <button
            key={act.page}
            className="ac-item"
            onClick={() => onPageChange(act.page)}
          >
            <div className={`ac-icon ac-icon-${act.variant}`}>
              {act.icon}
            </div>
            <div className="ac-lbl">
              {act.label.split('\n').map((line, i) => (
                <React.Fragment key={i}>
                  {line}
                  {i === 0 && <br />}
                </React.Fragment>
              ))}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
};
