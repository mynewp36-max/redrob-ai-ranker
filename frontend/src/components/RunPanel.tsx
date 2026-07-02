import React, { useRef } from 'react';

interface FileInfo {
  name: string;
  size: number;
}

interface RunPanelProps {
  title?: string;
  jdFile: FileInfo | null;
  candsFile: FileInfo | null;
  onUploadJD: (file: File) => void;
  onUploadCands: (file: File) => void;
  onRemoveJD: () => void;
  onRemoveCands: () => void;
  topK: number;
  onTopKChange: (val: number) => void;
  onRun: () => void;
  onReset: () => void;
  isLoading?: boolean;
  runButtonText?: string;
}

export const RunPanel: React.FC<RunPanelProps> = ({
  title = 'Configure & Run',
  jdFile,
  candsFile,
  onUploadJD,
  onUploadCands,
  onRemoveJD,
  onRemoveCands,
  topK,
  onTopKChange,
  onRun,
  onReset,
  isLoading = false,
  runButtonText = '🚀 Run AI Ranking Pipeline'
}) => {
  const jdRef = useRef<HTMLInputElement>(null);
  const candsRef = useRef<HTMLInputElement>(null);

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / 1048576).toFixed(1)} MB`;
  };

  const handleJdChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      onUploadJD(e.target.files[0]);
    }
  };

  const handleCandsChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      onUploadCands(e.target.files[0]);
    }
  };

  return (
    <div className="card-glass config-card">
      <div className="cc-hdr">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#EC4899" strokeWidth="2">
          <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
        </svg>
        {title}
      </div>
      
      {/* Step 1: Job Description */}
      <div className="cc-section">
        <span className="cc-lbl">1. Job Description</span>
        <input
          type="file"
          accept=".docx,.txt,.json"
          ref={jdRef}
          className="file-input-hidden"
          onChange={handleJdChange}
          disabled={isLoading}
        />
        
        {jdFile ? (
          <div>
            <div className="cc-file-box">
              <div className="cc-file-info">
                <span className="cc-file-icon">📄</span>
                <div>
                  <div className="cc-file-name">{jdFile.name}</div>
                  <div className="cc-file-size">{formatSize(jdFile.size)}</div>
                </div>
              </div>
              <span className="cc-check">✓</span>
            </div>
            <button 
              className="btn-outline" 
              onClick={() => {
                if (jdRef.current) jdRef.current.value = '';
                onRemoveJD();
              }} 
              disabled={isLoading}
              style={{ width: '100%', padding: '6px 12px', fontSize: '11px', height: 'auto', background: 'rgba(239, 68, 68, 0.04)', borderColor: 'rgba(239, 68, 68, 0.15)', color: '#fca5a5' }}
            >
              🗑 Remove File
            </button>
          </div>
        ) : (
          <div 
            className="cc-file-box empty" 
            onClick={() => {
              if (!isLoading) {
                jdRef.current?.click();
              }
            }}
            style={{ cursor: isLoading ? 'not-allowed' : 'pointer' }}
          >
            <span style={{ fontSize: '12px', color: 'var(--text-color-muted)' }}>+ Upload Job Criteria</span>
          </div>
        )}
        <div className="cc-hint">Supported: .docx, .txt, .json</div>
      </div>
      
      {/* Step 2: Candidates File */}
      <div className="cc-section">
        <span className="cc-lbl">2. Candidates File (JSONL)</span>
        <input
          type="file"
          accept=".jsonl,.json"
          ref={candsRef}
          className="file-input-hidden"
          onChange={handleCandsChange}
          disabled={isLoading}
        />
        
        {candsFile ? (
          <div>
            <div className="cc-file-box">
              <div className="cc-file-info">
                <span className="cc-file-icon">📂</span>
                <div>
                  <div className="cc-file-name">{candsFile.name}</div>
                  <div className="cc-file-size">{formatSize(candsFile.size)}</div>
                </div>
              </div>
              <span className="cc-check">✓</span>
            </div>
            <button 
              className="btn-outline" 
              onClick={() => {
                if (candsRef.current) candsRef.current.value = '';
                onRemoveCands();
              }} 
              disabled={isLoading}
              style={{ width: '100%', padding: '6px 12px', fontSize: '11px', height: 'auto', background: 'rgba(239, 68, 68, 0.04)', borderColor: 'rgba(239, 68, 68, 0.15)', color: '#fca5a5' }}
            >
              🗑 Remove File
            </button>
          </div>
        ) : (
          <div 
            className="cc-file-box empty" 
            onClick={() => {
              if (!isLoading) {
                candsRef.current?.click();
              }
            }}
            style={{ cursor: isLoading ? 'not-allowed' : 'pointer' }}
          >
            <span style={{ fontSize: '12px', color: 'var(--text-color-muted)' }}>+ Upload Candidates Database</span>
          </div>
        )}
        <div className="cc-hint">
          <span style={{ color: 'var(--color-orange)' }}>Max file size: 500 MB ⓘ</span> • Supported: .jsonl, .json
        </div>
      </div>
      
      <hr className="cc-divider" />
      
      {/* Step 3: Top-K Candidates */}
      <div className="cc-slider-wrapper">
        <div className="cc-k-row">
          <span className="cc-k-lbl">3. Top-K Candidates</span>
          <span className="cc-k-val">{topK}</span>
        </div>
        <input
          type="range"
          min="10"
          max="100"
          step="10"
          value={topK}
          onChange={(e) => onTopKChange(parseInt(e.target.value))}
          className="cc-slider"
        />
        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--font-size-xxs)', color: 'var(--text-color-muted)', marginTop: '6px', fontWeight: 'var(--font-weight-medium)' }}>
          <span>10</span>
          <span>100</span>
        </div>
      </div>
      
      <button
        className="btn-premium"
        onClick={onRun}
        disabled={!jdFile || !candsFile || isLoading}
        style={{ width: '100%', marginBottom: '10px', height: '42px' }}
      >
        {runButtonText}
      </button>
      
      <button
        className="btn-outline"
        onClick={onReset}
        disabled={isLoading}
        style={{ width: '100%', height: '38px' }}
      >
        ↺ Reset Configuration
      </button>
    </div>
  );
};
