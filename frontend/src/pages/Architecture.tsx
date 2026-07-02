import React, { useState } from 'react';

export const Architecture: React.FC = () => {
  const stages = [
    {
      icon: '📂',
      name: 'Data Loader',
      module: 'JSONLLoader',
      desc: 'Streams candidate profiles line‑by‑line with O(1) memory complexity.',
      details: [
        'Reads candidate database',
        'Streams JSONL',
        'Validates format'
      ]
    },
    {
      icon: '✅',
      name: 'Validator',
      module: 'CandidateValidator',
      desc: 'Performs schema validation checks and discards corrupt lines.',
      details: [
        'Required fields',
        'Schema validation',
        'Corruption detection'
      ]
    },
    {
      icon: '🧠',
      name: 'Feature Builder',
      module: 'FeatureBuilder',
      desc: 'Compiles structured candidate sub-features for evaluation.',
      details: [
        'Skill extraction',
        'Experience parsing',
        'Education parsing',
        'Certifications',
        'Signals'
      ]
    },
    {
      icon: '🔗',
      name: 'Semantic Match',
      module: 'EmbeddingProvider',
      desc: 'Computes cosine similarities against criteria vectors.',
      details: [
        'Embedding generation',
        'Similarity scoring',
        'Requirement matching'
      ]
    },
    {
      icon: '🏆',
      name: 'Scoring Engine',
      module: 'RankingEngine',
      desc: 'Applies penalty/bonus parameters and ranks candidates.',
      details: [
        'Weighted scoring',
        'Penalties',
        'Bonuses',
        'Final confidence'
      ]
    },
    {
      icon: '📄',
      name: 'CSV Export',
      module: 'CSVWriter',
      desc: 'Saves ranked top-K records into submission-ready CSV format.',
      details: [
        'Top-K filtering',
        'Rank generation',
        'CSV writing'
      ]
    }
  ];

  // Track the expanded state of each accordion module
  const [expanded, setExpanded] = useState<Record<number, boolean>>({
    0: false,
    1: false,
    2: false,
    3: false,
    4: false,
    5: false
  });

  const toggleExpand = (idx: number) => {
    setExpanded((prev) => ({
      ...prev,
      [idx]: !prev[idx]
    }));
  };

  return (
    <div className="workspace" style={{ gridTemplateColumns: '1fr' }}>
      <div className="workspace-left" style={{ gap: 'var(--spacing-md)' }}>
        <h3 style={{ marginBottom: 'var(--spacing-md)' }}>Pipeline Topology</h3>
        
        {stages.map((stage, idx) => {
          const isExpanded = !!expanded[idx];
          return (
            <React.Fragment key={stage.name}>
              {/* Accordion Module Container */}
              <div 
                className="card-glass" 
                style={{ 
                  padding: 0, 
                  overflow: 'hidden', 
                  borderLeft: '3.5px solid var(--color-purple)',
                  transition: 'all 250ms ease-in-out'
                }}
              >
                {/* Clickable Header */}
                <div 
                  onClick={() => toggleExpand(idx)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 'var(--spacing-md)',
                    padding: 'var(--spacing-md) var(--spacing-lg)',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                >
                  {/* Icon Block */}
                  <div style={{
                    fontSize: '24px',
                    background: 'rgba(255, 255, 255, 0.02)',
                    width: '40px',
                    height: '40px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--border-color-medium)',
                    flexShrink: 0
                  }}>
                    {stage.icon}
                  </div>
                  
                  {/* Title & Module Subtitle */}
                  <div style={{ flexGrow: 1 }}>
                    <div style={{ fontSize: 'var(--font-size-md)', fontWeight: 'bold', color: 'var(--text-color-primary)' }}>
                      {stage.name}
                    </div>
                    <div style={{ fontSize: 'var(--font-size-xxs)', color: 'var(--text-color-muted)', marginTop: '2px' }}>
                      Module: {stage.module}
                    </div>
                  </div>
                  
                  {/* Stage and Chevron Block */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-sm)' }}>
                    <span 
                      className="tc-tag" 
                      style={{ 
                        background: 'rgba(139, 92, 246, 0.1)', 
                        color: 'var(--color-purple)', 
                        borderColor: 'rgba(139, 92, 246, 0.2)', 
                        fontWeight: 'bold' 
                      }}
                    >
                      Stage {idx + 1}
                    </span>
                    
                    {/* Animated Chevron */}
                    <svg 
                      viewBox="0 0 24 24" 
                      width="18" 
                      height="18" 
                      fill="none" 
                      stroke="var(--text-color-muted)" 
                      strokeWidth="2.5" 
                      strokeLinecap="round" 
                      strokeLinejoin="round"
                      style={{
                        transform: isExpanded ? 'rotate(180deg)' : 'rotate(0deg)',
                        transition: 'transform 250ms cubic-bezier(0.4, 0, 0.2, 1)'
                      }}
                    >
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </div>

                {/* Smooth Expandable Body (CSS Grid 0fr -> 1fr Transition for auto-height) */}
                <div style={{
                  display: 'grid',
                  gridTemplateRows: isExpanded ? '1fr' : '0fr',
                  transition: 'grid-template-rows 250ms cubic-bezier(0.4, 0, 0.2, 1)',
                  overflow: 'hidden'
                }}>
                  <div style={{ minHeight: 0 }}>
                    {/* Content Glass Panel Area */}
                    <div style={{
                      padding: 'var(--spacing-md) var(--spacing-lg) var(--spacing-lg)',
                      borderTop: '1px solid rgba(255, 255, 255, 0.05)',
                      background: 'rgba(0, 0, 0, 0.12)'
                    }}>
                      {/* Short Description */}
                      <p style={{ 
                        fontSize: 'var(--font-size-sm)', 
                        color: 'var(--text-color-secondary)', 
                        margin: '0 0 var(--spacing-sm)', 
                        lineHeight: '1.4' 
                      }}>
                        {stage.desc}
                      </p>
                      
                      {/* Bullet Details */}
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                        {stage.details.map((bullet, i) => (
                          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <span style={{ color: 'var(--color-purple)', fontSize: '10px' }}>✦</span>
                            <span style={{ fontSize: 'var(--font-size-xs)', color: 'var(--text-color-muted)' }}>
                              {bullet}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              {/* Pipeline Flow Indicator spacer */}
              {idx < stages.length - 1 && (
                <div style={{ textAlign: 'center', color: 'var(--color-pink)', fontSize: '16px', padding: '4px 0', userSelect: 'none' }}>
                  ↓
                </div>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};
