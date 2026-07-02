import React, { useState, useEffect, useRef } from 'react';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { MetricCard } from './components/MetricCard';
import { ProgressCard, PipelineStage } from './components/ProgressCard';
import { CandidateTable, CandidateRow } from './components/CandidateTable';
import { RunPanel } from './components/RunPanel';
import { QuickActions } from './components/QuickActions';

// Page Views
import { LiveProgress } from './pages/LiveProgress';
import { Results } from './pages/Results';
import { Analytics } from './pages/Analytics';
import { Candidates } from './pages/Candidates';
import { Architecture } from './pages/Architecture';
import { Benchmark } from './pages/Benchmark';
import { Export } from './pages/Export';
import { Settings } from './pages/Settings';

import { api, JobStatusResponse, CandidateResult, RunSummaryResponse } from './api/client';
import './styles/components.css';

/** Maps a raw backend CandidateResult into the richer CandidateRow used by every UI component. */
const mapResult = (r: CandidateResult): CandidateRow => ({
  rank: r.rank,
  candidate_id: r.candidate_id,
  score: r.score,
  confidence: r.confidence ?? Math.min(Math.round(r.score * 1.1), 99),
  is_qualified: r.is_qualified ?? true,
  status: (r.is_qualified ?? true) ? 'Qualified' : 'Review',
  reasoning: r.reasoning || 'N/A',
  strengths_explanation: r.strengths_explanation || 'N/A',
  gaps_explanation: r.gaps_explanation || 'N/A',
  matched_mandatory_skills: r.matched_mandatory_skills ?? [],
  matched_preferred_skills: r.matched_preferred_skills ?? [],
  missing_mandatory_skills: r.missing_mandatory_skills ?? [],
  strongest_matching_requirement: r.strongest_matching_requirement || 'N/A',
  top_missing_requirement: r.top_missing_requirement || 'N/A',
  total_years_experience: r.total_years_experience ?? 0,
  has_career_gap: r.has_career_gap ?? false,
  is_actively_looking: r.is_actively_looking ?? false,
});


export const App: React.FC = () => {
  // Navigation
  const [currentPage, setCurrentPage] = useState<string>('Dashboard');

  // Input Files configuration
  const [jdFile, setJdFile] = useState<{ name: string; size: number } | null>(null);
  const [candsFile, setCandsFile] = useState<{ name: string; size: number } | null>(null);

  const [jdPath, setJdPath] = useState<string | null>(null);
  const [candsPath, setCandsPath] = useState<string | null>(null);
  const [topK, setTopK] = useState<number>(100);

  // Execution states
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const pipelineIdRef = useRef<string | null>(null);
  const pollTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  // Each call to startPolling creates a new generation; the previous generation's closure checks this and exits.
  const pollGenerationRef = useRef<number>(0);

  const [runSummary, setRunSummary] = useState<RunSummaryResponse | null>(null);
  const [jobStatus, setJobStatus] = useState<JobStatusResponse | null>(null);
  const [candidateResults, setCandidateResults] = useState<CandidateRow[]>([]);
  const [selectedCandidate, setSelectedCandidate] = useState<CandidateRow | null>(null);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [lastLogLine, setLastLogLine] = useState<string>('System idle. Configure inputs and click Run.');

  // Pre-load default mock file data if present and restore job status
  useEffect(() => {
    setJdFile({ name: 'job_description.docx', size: 40243 });
    setJdPath('data/job_description.docx');
    setCandsFile({ name: 'candidates.jsonl', size: 487265112 });
    setCandsPath('data/candidates.jsonl');

    const checkPersistedJob = async () => {
      const persistedJobId = localStorage.getItem('currentJobId');
      if (persistedJobId) {
        try {
          const summary = await api.getRunSummary(persistedJobId);
          setRunSummary(summary);
          setJobStatus({
            status: summary.status,
            processed: summary.validCandidates,
            total: summary.totalCandidates,
            progress: summary.progress,
            speed: summary.throughput,
            memory: summary.peakMemory,
            elapsed: summary.runtime,
            eta: summary.eta,
            stage: summary.stage,
            logs: summary.logs,
            error: summary.error
          });

          if (summary.status === 'running' || summary.status === 'queued') {
            setIsProcessing(true);
            setCurrentJobId(persistedJobId);
            setCurrentPage('Live Progress');
            startPolling(persistedJobId);
          } else if (summary.status === 'complete') {
            setIsProcessing(false);
            setCurrentJobId(persistedJobId);
            setTopK(summary.topK);
            setCandidateResults(summary.rankedCandidates.map(mapResult));
            setCurrentPage('Results');
          } else if (summary.status === 'failed') {
            localStorage.removeItem('currentJobId');
            setCurrentJobId(null);
          }
        } catch (err: any) {
          localStorage.removeItem('currentJobId');
          setCurrentJobId(null);
        }
      } else {
        // No active running job, load the latest completed run summary if available
        try {
          const summary = await api.getLatestRunSummary();
          if (summary) {
            setRunSummary(summary);
            setCandidateResults(summary.rankedCandidates.map(mapResult));
            setTopK(summary.topK);
          }
        } catch (e) {
          console.error(e);
        }
      }
    };

    checkPersistedJob();
  }, []);

  // Poll active pipeline job status
  const stopPolling = () => {
    if (pollTimerRef.current) {
      clearTimeout(pollTimerRef.current);
      pollTimerRef.current = null;
    }
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    pipelineIdRef.current = null;
    // Bump generation to invalidate all running poll closures
    pollGenerationRef.current += 1;
  };

  const startPolling = (jobId: string) => {
    // Kill any previous poll loop before starting a new one
    stopPolling();

    console.log("Starting polling:");
    console.log(`Pipeline ID: ${jobId}`);

    pipelineIdRef.current = jobId;
    setCurrentJobId(jobId);

    // Capture the generation at the time this poll loop was created.
    // If the generation number changes, this loop exits immediately.
    const myGeneration = pollGenerationRef.current;

    const poll = async () => {
      // Guard 1: generation changed means stopPolling() was called — exit immediately
      if (pollGenerationRef.current !== myGeneration) {
        console.log("Stopping polling:");
        console.log("Polling finished.");
        return;
      }
      // Guard 2: pipelineId was cleared
      const currentPipelineId = pipelineIdRef.current;
      if (!currentPipelineId) {
        console.log("Stopping polling:");
        console.log("Polling finished.");
        return;
      }

      try {
        const summary = await api.getRunSummary(currentPipelineId);
        
        // Check generation again after the await (network call may have taken time)
        if (pollGenerationRef.current !== myGeneration) {
          console.log("Stopping polling:");
          console.log("Polling finished.");
          return;
        }

        setRunSummary(summary);
        setJobStatus({
          status: summary.status,
          processed: summary.validCandidates,
          total: summary.totalCandidates,
          progress: summary.progress,
          speed: summary.throughput,
          memory: summary.peakMemory,
          elapsed: summary.runtime,
          eta: summary.eta,
          stage: summary.stage,
          logs: summary.logs,
          error: summary.error
        });

        if (summary.status === 'complete') {
          setIsProcessing(false);
          setLastLogLine('Pipeline completed successfully! Loading results...');
          setCandidateResults(summary.rankedCandidates.map(mapResult));

          console.log("Stopping polling:");
          console.log("Polling finished.");
          stopPolling();
          setCurrentPage('Results');
        } else if (summary.status === 'failed') {
          setIsProcessing(false);
          setLastLogLine(`Pipeline run failed: ${summary.error || 'Unknown error'}`);

          console.log("Stopping polling:");
          console.log("Polling finished.");
          stopPolling();
          localStorage.removeItem('currentJobId');
          setCurrentJobId(null);
        } else {
          pollTimerRef.current = setTimeout(poll, 1000);
        }
      } catch (err: any) {
        // Transient network error — retry only if still the active generation
        if (pollGenerationRef.current === myGeneration) {
          console.error('Polling status failed:', err);
          pollTimerRef.current = setTimeout(poll, 1000);
        }
      }
    };

    poll();
  };

  // Cleanup all polling when the component unmounts
  useEffect(() => {
    return () => {
      stopPolling();
    };
  }, []);

  useEffect(() => {
    if (currentJobId) {
      console.log(`Active Pipeline Job ID: ${currentJobId}`);
    }
  }, [currentJobId]);

  useEffect(() => {
    console.log(`Pipeline Logger: ${lastLogLine}`);
  }, [lastLogLine]);

  useEffect(() => {
    if (jobStatus) {
      console.log(`Job Status: ${jobStatus.status} - progress: ${jobStatus.progress}%`);
    }
  }, [jobStatus]);

  // Actions
  const handleUploadJD = async (file: File) => {
    try {
      setLastLogLine(`Uploading job criteria: ${file.name}...`);
      const res = await api.uploadJd(file);
      setJdFile({ name: file.name, size: file.size });
      setJdPath(res.saved_path);
      setLastLogLine(`JD criteria verified: ${file.name}`);
    } catch (err) {
      setLastLogLine(`JD upload failed: ${err}`);
    }
  };

  const handleUploadCands = async (file: File) => {
    try {
      setLastLogLine(`Uploading candidates database: ${file.name}...`);
      const res = await api.uploadCandidates(file);
      setCandsFile({ name: file.name, size: file.size });
      setCandsPath(res.saved_path);
      setLastLogLine(`Candidates file uploaded: ${file.name}`);
    } catch (err) {
      setLastLogLine(`Candidates upload failed: ${err}`);
    }
  };

  const handleRun = async () => {
    const finalCands = candsPath || 'data/candidates.jsonl';
    const finalJd = jdPath || 'data/job_description.docx';
    
    try {
      setIsProcessing(true);
      setCandidateResults([]);
      setSelectedCandidate(null);
      setRunSummary(null); // Clear previous run completely
      setJobStatus({
        status: 'running',
        progress: 0,
        processed: 0,
        total: 0,
        speed: 0,
        memory: 0,
        elapsed: 0,
        eta: 'calculating...',
        stage: 'Validation',
        logs: ['Loading candidates...']
      });
      setLastLogLine('');
      const res = await api.runPipeline(finalCands, finalJd, topK);
      localStorage.setItem('currentJobId', res.job_id);
      localStorage.setItem('currentTopK', String(topK));
      setCurrentPage('Live Progress');
      startPolling(res.job_id);
    } catch (err) {
      setIsProcessing(false);
      setLastLogLine(`Failed to launch ranking: ${err}`);
    }
  };

  const handleReset = () => {
    setJdFile({ name: 'job_description.docx', size: 40243 });
    setJdPath('data/job_description.docx');
    setCandsFile({ name: 'candidates.jsonl', size: 487265112 });
    setCandsPath('data/candidates.jsonl');
    setTopK(100);
    setCandidateResults([]);
    setSelectedCandidate(null);
    setRunSummary(null); // Clear previous run completely
    setLastLogLine('Parameters reset to default.');
  };

  // Derived consistent states
  const hasResults = candidateResults.length > 0;

  // Timeline stages mapping for ProgressCard
  const getPipelineStages = (): PipelineStage[] => {
    const stage = runSummary?.stage || 'Validation';
    const status = runSummary?.status || 'queued';
    const total = runSummary?.totalCandidates || 0;
    const processed = runSummary?.validCandidates || 0;
    
    const getStageStatus = (stageName: string): 'complete' | 'active' | 'pending' => {
      if (status === 'complete') return 'complete';
      if (status === 'failed') return 'pending';
      
      const stagesOrder = ['Validation', 'Feature Engineering', 'Semantic Match', 'Ranking', 'Export'];
      const currentIndex = stagesOrder.indexOf(stage);
      const targetIndex = stagesOrder.indexOf(stageName);
      
      if (targetIndex < currentIndex) return 'complete';
      if (targetIndex === currentIndex) return 'active';
      return 'pending';
    };

    return [
      { name: 'Validation', count: total.toLocaleString(), status: getStageStatus('Validation'), icon: '✓' },
      { name: 'Feature Eng.', count: total.toLocaleString(), status: getStageStatus('Feature Engineering'), icon: '✓' },
      { name: 'Semantic Match', count: processed.toLocaleString(), status: getStageStatus('Semantic Match'), icon: '✓' },
      { name: 'Ranking', count: `Top ${topK}`, status: getStageStatus('Ranking'), icon: '🏆' },
      { name: 'Export', count: status === 'complete' ? 'Complete' : 'Pending', status: getStageStatus('Export'), icon: '📄' }
    ];
  };

  return (
    <div className="app-shell">
      <Sidebar currentPage={currentPage} onPageChange={setCurrentPage} hasResults={hasResults} />

      <main className="main-content">
        <Header title={currentPage === 'Dashboard' ? 'Welcome back, Recruiter! 👋' : `${currentPage} Panel`} />

        {currentPage === 'Dashboard' && (
          <div className="workspace">
            <div className="workspace-left">
              <div className="kpi-row">
                <MetricCard
                  label="Total Candidates"
                  value={runSummary ? runSummary.processedCandidates.toLocaleString() : '0'}
                  subtext="Processed"
                  icon={<span>👥</span>}
                  variant="purple"
                />
                <MetricCard
                  label="Total Runtime"
                  value={runSummary ? `${runSummary.runtime.toFixed(1)}s` : '0.0s'}
                  subtext="Real-time"
                  icon={<span>⏱</span>}
                  variant="green"
                />
                <MetricCard
                  label="Peak Memory"
                  value={runSummary ? `${runSummary.peakMemory.toFixed(2)} MB` : '0.00 MB'}
                  subtext="Ultra Efficient"
                  icon={<span>⚡</span>}
                  variant="blue"
                />
              </div>

              <ProgressCard
                progressPct={runSummary ? runSummary.progress : 0.0}
                processedCount={runSummary ? runSummary.validCandidates : 0}
                totalCount={runSummary ? runSummary.totalCandidates : 0}
                stages={getPipelineStages()}
                timeLeft={runSummary?.eta || 'calculating...'}
              />
              <CandidateTable
                rows={candidateResults.slice(0, 5)}
                onViewAll={() => setCurrentPage('Results')}
              />
            </div>

            <div className="workspace-right">
              <RunPanel
                jdFile={jdFile}
                candsFile={candsFile}
                onUploadJD={handleUploadJD}
                onUploadCands={handleUploadCands}
                onRemoveJD={() => { setJdFile(null); setJdPath(null); }}
                onRemoveCands={() => { setCandsFile(null); setCandsPath(null); }}
                topK={topK}
                onTopKChange={setTopK}
                onRun={handleRun}
                onReset={handleReset}
                isLoading={isProcessing}
              />

              <QuickActions onPageChange={setCurrentPage} />
            </div>
          </div>
        )}

        {currentPage === 'Live Progress' && (
          <LiveProgress summary={runSummary} />
        )}{currentPage === 'Results' && (
          <Results
            rows={candidateResults}
            selectedCandidate={selectedCandidate}
            onSelectCandidate={setSelectedCandidate}
          />
        )}

        {currentPage === 'Analytics' && (
          <Analytics summary={runSummary} />
        )}

        {currentPage === 'Architecture' && <Architecture />}

        {currentPage === 'Candidates' && (
          <Candidates rows={candidateResults} />
        )}

        {currentPage === 'Benchmark' && (
          <Benchmark
            speed={runSummary?.throughput ?? 0}
            elapsed={runSummary?.runtime ?? 0}
            memory={runSummary?.peakMemory ?? 0}
          />
        )}

        {currentPage === 'Export' && <Export outputFileExists={hasResults} jobId={currentJobId} />}

        {currentPage === 'Settings' && <Settings />}
      </main>
    </div>
  );
};

export default App;
