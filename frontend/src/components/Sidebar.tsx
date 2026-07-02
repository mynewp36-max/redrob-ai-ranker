import React from 'react';
import { SystemStatus } from './SystemStatus';

interface NavItem {
  page: string;
  label: string;
  icon: string;
}

interface SidebarProps {
  currentPage: string;
  onPageChange: (page: string) => void;
  hasResults?: boolean;
  version?: string;
}

const NAV_ITEMS: NavItem[] = [
  { page: 'Dashboard', label: 'Dashboard', icon: '☖' },
  { page: 'Live Progress', label: 'Live Progress', icon: '⏱' },
  { page: 'Results', label: 'Results', icon: '📂' },
  { page: 'Analytics', label: 'Analytics', icon: '📈' },
  { page: 'Candidates', label: 'Candidates', icon: '👥' },
  { page: 'Architecture', label: 'Architecture', icon: '🔧' },
  { page: 'Benchmark', label: 'Benchmark', icon: '⚡' },
  { page: 'Export', label: 'Export', icon: '💾' },
  { page: 'Settings', label: 'Settings', icon: '⚙' }
];

export const Sidebar: React.FC<SidebarProps> = ({
  currentPage,
  onPageChange,
  hasResults = false,
  version = 'v2.0.0 • Elite Edition'
}) => {
  return (
    <div className="sidebar-wrapper">
      <div className="sb-logo-area">
        <div className="sb-logo-badge">R</div>
        <div className="sb-logo-text">
          <div className="sb-brand">REDROB AI</div>
          <div className="sb-sub">RECRUITER</div>
        </div>
        <div className="sb-collapse">&lt;&lt;</div>
      </div>
      
      <div className="sb-nav-list">
        {NAV_ITEMS.map((item) => {
          const needsResults = ['Results', 'Analytics', 'Candidates', 'Export'].includes(item.page);
          const isDisabled = needsResults && !hasResults;
          
          return (
            <button
              key={item.page}
              className={`sb-nav-item ${currentPage === item.page ? 'active' : ''} ${isDisabled ? 'disabled' : ''}`}
              onClick={() => !isDisabled && onPageChange(item.page)}
              style={isDisabled ? { opacity: 0.5, cursor: 'not-allowed' } : {}}
            >
              <span className="sb-nav-icon">{item.icon}</span>
              <span className="sb-nav-label">{item.label}</span>
            </button>
          );
        })}
      </div>
      
      <div className="sb-footer">
        <SystemStatus />
        <div className="sb-version">{version}</div>
      </div>
    </div>
  );
};
