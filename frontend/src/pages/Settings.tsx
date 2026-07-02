import React, { useState } from 'react';

export const Settings: React.FC = () => {
  const [weights, setWeights] = useState({
    semantic: 60,
    experience: 25,
    education: 15
  });

  const handleWeightChange = (key: 'semantic' | 'experience' | 'education', val: number) => {
    setWeights(prev => ({
      ...prev,
      [key]: val
    }));
  };

  return (
    <div className="workspace" style={{ gridTemplateColumns: '1fr' }}>
      <div className="workspace-left" style={{ gap: 'var(--spacing-md)' }}>
        <div className="card-glass" style={{ padding: 'var(--spacing-lg)' }}>
          <h3 style={{ marginBottom: 'var(--spacing-sm)' }}>Platform Settings</h3>
          <p style={{ color: 'var(--text-color-muted)', marginBottom: 'var(--spacing-xl)', fontSize: 'var(--font-size-sm)' }}>
            Configure model weighting ratios and backend API settings.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-lg)' }}>
            <div>
              <h4 style={{ marginBottom: 'var(--spacing-sm)', fontSize: 'var(--font-size-md)' }}>Scoring Weights Selection</h4>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-md)', marginTop: 'var(--spacing-sm)' }}>
                {[
                  { key: 'semantic', label: 'Semantic Matching Weight', value: weights.semantic },
                  { key: 'experience', label: 'Experience Signals Weight', value: weights.experience },
                  { key: 'education', label: 'Education Match Weight', value: weights.education }
                ].map(item => (
                  <div key={item.key}>
                    <div style={{ display: 'flex', justifySelf: 'stretch', justifyContent: 'space-between', fontSize: 'var(--font-size-sm)', marginBottom: '4px' }}>
                      <span>{item.label}</span>
                      <span style={{ fontWeight: 'bold', color: 'var(--color-purple)' }}>{item.value}%</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="100"
                      value={item.value}
                      onChange={(e) => handleWeightChange(item.key as any, parseInt(e.target.value))}
                      className="cc-slider"
                    />
                  </div>
                ))}
              </div>
            </div>

            <hr className="cc-divider" />

            <div>
              <h4 style={{ marginBottom: 'var(--spacing-xs)', fontSize: 'var(--font-size-md)' }}>API Configuration Connection</h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-sm)', marginTop: 'var(--spacing-sm)' }}>
                <div>
                  <span style={{ fontSize: 'var(--font-size-xxs)', fontWeight: 'bold', color: 'var(--text-color-muted)' }}>BACKEND SERVICE URL</span>
                  <input
                    type="text"
                    readOnly
                    value="http://localhost:8000"
                    style={{
                      width: '100%',
                      padding: '10px var(--spacing-sm)',
                      background: 'rgba(255, 255, 255, 0.02)',
                      border: '1px solid var(--border-color-medium)',
                      borderRadius: 'var(--radius-sm)',
                      color: 'var(--text-color-secondary)',
                      fontSize: 'var(--font-size-sm)',
                      marginTop: '4px',
                      outline: 'none'
                    }}
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
