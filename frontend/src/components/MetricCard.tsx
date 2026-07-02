import React from 'react';

interface MetricCardProps {
  label: string;
  value: string;
  subtext: string;
  icon: React.ReactNode;
  variant: 'purple' | 'green' | 'blue';
}

export const MetricCard: React.FC<MetricCardProps> = ({
  label,
  value,
  subtext,
  icon,
  variant
}) => {
  return (
    <div className={`card-glass kpi-card kpi-card-${variant}`}>
      <div className={`kpi-icon-container kpi-icon-${variant}`}>
        {icon}
      </div>
      <div className="kpi-info">
        <div className="kpi-label">{label}</div>
        <div className="kpi-value">{value}</div>
        <div className="kpi-subtext">{subtext}</div>
      </div>
    </div>
  );
};
