import React from 'react';

interface SystemStatusProps {
  status?: 'operational' | 'warning' | 'critical';
  label?: string;
  message?: string;
}

export const SystemStatus: React.FC<SystemStatusProps> = ({
  status = 'operational',
  label = 'System Status',
  message = 'All Systems Operational'
}) => {
  return (
    <div className="sb-status-box">
      <div className="sb-status-header">
        <span className={`sb-status-dot sb-status-dot-${status}`} />
        <span className="sb-status-title">{label}</span>
      </div>
      <div className="sb-status-desc">{message}</div>
      <svg viewBox="0 0 160 36" width="100%" height="36" style={{ display: 'block', marginTop: '4px' }}>
        <defs>
          <linearGradient id="sbGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#8B5CF6"/>
            <stop offset="50%" stopColor="#10B981"/>
            <stop offset="100%" stopColor="#F59E0B"/>
          </linearGradient>
          <linearGradient id="sbFill" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="rgba(16,185,129,0.2)"/>
            <stop offset="100%" stopColor="rgba(16,185,129,0)"/>
          </linearGradient>
        </defs>
        <path d="M0 28 Q 10 20 20 24 T 40 18 T 60 22 T 80 14 T 100 18 T 120 12 T 140 16 T 160 10" fill="none" stroke="url(#sbGrad)" strokeWidth="2" strokeLinecap="round"/>
        <path d="M0 28 Q 10 20 20 24 T 40 18 T 60 22 T 80 14 T 100 18 T 120 12 T 140 16 T 160 10 L 160 36 L 0 36 Z" fill="url(#sbFill)" opacity="0.5"/>
      </svg>
    </div>
  );
};
