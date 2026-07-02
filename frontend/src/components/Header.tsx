import React from 'react';

interface HeaderProps {
  title?: string;
  subtitle?: string;
  avatarInitials?: string;
  notificationCount?: number;
}

export const Header: React.FC<HeaderProps> = ({
  title = 'Welcome back, Recruiter! 👋',
  subtitle = 'AI-Powered Candidate Ranking & Intelligence Platform',
  avatarInitials = 'AR',
  notificationCount = 3
}) => {
  return (
    <div className="top-header">
      <div className="th-welcome">
        <h1 className="th-title">
          {title.includes('Recruiter!') ? (
            <>
              Welcome back, <span>Recruiter!</span> 👋
            </>
          ) : (
            title
          )}
        </h1>
        <p className="th-sub">{subtitle}</p>
      </div>
      
      <div className="th-actions">
        <div className="th-icon-btn">
          <span>🔔</span>
          {notificationCount > 0 && <span className="th-badge">{notificationCount}</span>}
        </div>
        <div className="th-icon-btn">
          <span>❓</span>
        </div>
        <div className="th-avatar">{avatarInitials}</div>
        <span className="th-arrow">▼</span>
      </div>
    </div>
  );
};
