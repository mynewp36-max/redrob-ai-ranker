"""
Redrob AI Ranker — FastAPI backend server.

Thin HTTP wrapper around the existing ranking pipeline.
All business logic stays inside the `redrob` package.
This module provides clean REST endpoints for the frontend to consume.

Start with:
    uvicorn api.server:app --reload --port 8000
"""

import os
import sys
import csv
import json
import uuid
import asyncio
import tempfile
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

# ── Ensure project root is in sys.path ──────────────────────────────────────
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from redrob.core.logger import logger
from redrob.config.manager import config

# ── Application Setup ────────────────────────────────────────────────────────
app = FastAPI(
    title="Redrob AI Ranker API",
    description="Production API for the AI-powered candidate ranking pipeline.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow local frontend dev server (Vite default ports 3000-3002)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
        "http://localhost:3003",
        "http://127.0.0.1:3003",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── In-memory job registry ───────────────────────────────────────────────────
# Maps job_id → { status, progress, processed, total, speed, memory, error, output_path }
_JOBS: Dict[str, Dict[str, Any]] = {}
_JOBS_LOCK = threading.Lock()

OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)


# ════════════════════════════════════════════════════════════════════════════
# MODELS
# ════════════════════════════════════════════════════════════════════════════

class JobStatus(BaseModel):
    status: str          # queued | running | complete | failed
    processed: int
    total: int
    progress: float      # 0.0 - 100.0
    speed: float         # candidates/sec
    memory: float        # MB
    elapsed: float       # seconds
    eta: str
    stage: str
    logs: List[str]
    elapsed_time: float
    memory_mb: float
    error: Optional[str] = None


class RankResult(BaseModel):
    rank: int
    candidate_id: str
    score: float
    reasoning: str


class PipelineConfig(BaseModel):
    top_k: int = 100


# ════════════════════════════════════════════════════════════════════════════
# HEALTH
# ════════════════════════════════════════════════════════════════════════════

@app.get("/health", tags=["System"])
def health_check() -> Dict[str, str]:
    """Returns API health status."""
    return {"status": "ok", "version": "2.0.0"}


# ════════════════════════════════════════════════════════════════════════════
# FILE UPLOAD
# ════════════════════════════════════════════════════════════════════════════

@app.post("/upload/jd", tags=["Files"])
async def upload_job_description(file: UploadFile = File(...)) -> Dict[str, str]:
    """
    Accepts a Job Description file (.docx / .txt / .json).
    Saves it server-side and returns the saved path for subsequent pipeline runs.
    """
    allowed_suffixes = {".docx", ".txt", ".json"}
    suffix = Path(file.filename or "jd.txt").suffix.lower()
    if suffix not in allowed_suffixes:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}. Use .docx, .txt, or .json.")

    dest = DATA_DIR / f"jd_{uuid.uuid4().hex[:8]}{suffix}"
    content = await file.read()
    dest.write_bytes(content)

    logger.info(f"JD uploaded → {dest} ({len(content):,} bytes)")
    return {
        "filename": file.filename,
        "saved_path": str(dest),
        "size_bytes": str(len(content)),
    }


@app.post("/upload/candidates", tags=["Files"])
async def upload_candidates(file: UploadFile = File(...)) -> Dict[str, str]:
    """
    Accepts a candidates file (.jsonl / .json).
    Saves it server-side and returns the saved path.
    """
    allowed_suffixes = {".jsonl", ".json"}
    suffix = Path(file.filename or "candidates.jsonl").suffix.lower()
    if suffix not in allowed_suffixes:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}. Use .jsonl or .json.")

    dest = DATA_DIR / f"candidates_{uuid.uuid4().hex[:8]}{suffix}"
    content = await file.read()
    dest.write_bytes(content)

    # Fast line count (approximate total)
    line_count = content.count(b"\n") + (1 if content and not content.endswith(b"\n") else 0)

    logger.info(f"Candidates uploaded → {dest} ({line_count:,} lines, {len(content):,} bytes)")
    return {
        "filename": file.filename,
        "saved_path": str(dest),
        "size_bytes": str(len(content)),
        "line_count": str(line_count),
    }


# ════════════════════════════════════════════════════════════════════════════
# PIPELINE EXECUTION (In-Process)
# ════════════════════════════════════════════════════════════════════════════

import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from redrob.app import AppContainer
from redrob.config.manager import config
from redrob.utils.csv_writer import CSVWriter

# Initialize once
config.load_config()

# ── Validate critical ranking config at startup ─────────────────────────────
_weights = config.get("weights", {})
_sem_w   = config.get("semantic_weight", None)
_feat_w  = config.get("feature_weight", None)
if not _weights:
    logger.warning(
        "RANKING CONFIG MISSING: 'weights' key not found in config.yaml. "
        "All feature scores will be 0.0. Add ranking weights to config.yaml."
    )
if _sem_w is None or float(_sem_w) == 0.0:
    logger.warning(
        "RANKING CONFIG: 'semantic_weight' is 0.0 or missing. "
        "Semantic similarity will NOT contribute to scores."
    )
orchestrator = AppContainer.get_orchestrator()
worker_pool = ThreadPoolExecutor(max_workers=4)

def load_jd(filepath: str):
    from redrob.services.jd.document_loader import DocumentLoader, JDTextParser
    from redrob.services.jd.builder import JDKnowledgeBuilder
    
    loader = DocumentLoader()
    parser = JDTextParser()
    builder = JDKnowledgeBuilder()
    
    content = loader.load(filepath)
    if isinstance(content, str):
        raw_jd = parser.parse(content)
    else:
        raw_jd = content
        
    return builder.build(raw_jd)

class JobManager:
    def __init__(self):
        self.jobs = {}
        self.lock = threading.Lock()
        self.results_cache = {}

    def create_job(self, candidates_path, jd_path, output_path, top_k):
        job_id = uuid.uuid4().hex
        with self.lock:
            self.jobs[job_id] = {
                "status": "queued",
                "processed": 0,
                "skipped": 0,
                "total": 0,
                "progress": 0.0,
                "speed": 0.0,
                "memory": 0.0,
                "elapsed": 0.0,
                "eta": "calculating...",
                "stage": "Validation",
                "logs": ["Loading candidates..."],
                "output_path": output_path,
                "candidates_path": candidates_path,
                "jd_path": jd_path,
                "top_k": top_k,
                "error": None
            }
        return job_id
        
    def update_job(self, job_id, **kwargs):
        with self.lock:
            if job_id in self.jobs:
                self.jobs[job_id].update(kwargs)

    def update_progress(self, job_id, processed, total, speed, memory, elapsed, eta, stage, log_message=None, skipped=0):
        with self.lock:
            if job_id in self.jobs:
                job = self.jobs[job_id]
                job["processed"] = processed - skipped
                job["skipped"] = skipped
                job["total"] = total
                job["progress"] = (processed / total * 100.0) if total > 0 else 0.0
                job["speed"] = speed
                job["memory"] = memory
                job["elapsed"] = elapsed
                job["eta"] = eta
                job["stage"] = stage
                if log_message and log_message not in job["logs"]:
                    job["logs"].append(log_message)

    def get_job(self, job_id):
        with self.lock:
            return self.jobs.get(job_id)
            
    def set_result(self, job_id, result):
        with self.lock:
            self.results_cache[job_id] = result

    def get_result(self, job_id):
        with self.lock:
            return self.results_cache.get(job_id)

job_manager = JobManager()

latest_run_summary: Optional[Dict[str, Any]] = None

def compute_run_summary(job_id: str, job: Dict[str, Any], results: List[Any], started_at: float, finished_at: float) -> Dict[str, Any]:
    scores = [r[0].final_score for r in results]
    total_evaluated = job["processed"] + job["skipped"]
    
    peak_score = max(scores) if scores else 0.0
    avg_score = sum(scores) / len(scores) if scores else 0.0
    
    excellent = sum(1 for s in scores if s >= 80)
    good = sum(1 for s in scores if 65 <= s < 80)
    fair = sum(1 for s in scores if 50 <= s < 65)
    disqualified = sum(1 for s in scores if s < 50)
    
    career_gap = sum(1 for r in results if r[1].evidence.has_career_gap)
    missing_skills = sum(1 for r in results if len(r[1].evidence.missing_mandatory_skills) > 0)
    below_threshold = disqualified
    
    active_seekers = sum(1 for r in results if r[1].evidence.is_actively_looking)
    matched_mandatory = sum(1 for r in results if len(r[1].evidence.matched_mandatory_skills) > 0)
    senior_candidates = sum(1 for r in results if r[1].evidence.total_years_experience >= 5.0)

    histogram = [0] * 10
    for s in scores:
        bucket = min(9, int(s // 10))
        histogram[bucket] += 1

    ranked_candidates = []
    for rank_idx, (ranking, explanation) in enumerate(results, start=1):
        ev = explanation.evidence
        reasoning_str = explanation.strengths_explanation
        if explanation.gaps_explanation:
            reasoning_str += " " + explanation.gaps_explanation
        ranked_candidates.append({
            "rank": rank_idx,
            "candidate_id": ranking.candidate_id,
            "score": float(f"{ranking.final_score:.3f}"),
            "confidence": round(ranking.confidence_score * 100, 1),
            "is_qualified": ranking.is_qualified,
            "status": "Qualified" if ranking.is_qualified else "Review",
            "reasoning": reasoning_str,
            "strengths_explanation": explanation.strengths_explanation or "N/A",
            "gaps_explanation": explanation.gaps_explanation or "N/A",
            "matched_mandatory_skills": ev.matched_mandatory_skills,
            "matched_preferred_skills": ev.matched_preferred_skills,
            "missing_mandatory_skills": ev.missing_mandatory_skills,
            "strongest_matching_requirement": ev.strongest_matching_requirement or "N/A",
            "top_missing_requirement": ev.top_missing_requirement or "N/A",
            "total_years_experience": ev.total_years_experience,
            "has_career_gap": ev.has_career_gap,
            "is_actively_looking": ev.is_actively_looking,
        })
        
    runtime = finished_at - started_at
    throughput = total_evaluated / runtime if runtime > 0 else 0.0
    
    import datetime
    started_str = datetime.datetime.fromtimestamp(started_at).isoformat()
    finished_str = datetime.datetime.fromtimestamp(finished_at).isoformat()

    return {
        "runId": job_id,
        "status": "complete",
        "progress": job.get("progress", 100.0),
        "stage": job.get("stage", "Export"),
        "logs": job.get("logs", []),
        "eta": "00:00",
        "startedAt": started_str,
        "finishedAt": finished_str,
        "totalCandidates": job["total"],
        "processedCandidates": total_evaluated,
        "validCandidates": job["processed"],
        "invalidCandidates": job["skipped"],
        "topK": job["top_k"],
        "peakScore": round(peak_score, 2),
        "averageScore": round(avg_score, 2),
        "runtime": round(runtime, 2),
        "peakMemory": round(job["memory"], 2),
        "throughput": round(throughput, 1),
        "rankedCandidates": ranked_candidates,
        "exportedCandidates": len(ranked_candidates),
        "histogram": histogram,
        "tierDistribution": {
            "excellent": excellent,
            "good": good,
            "fair": fair,
            "disqualified": disqualified
        },
        "bonusDistribution": {
            "activeJobSeekers": active_seekers,
            "matchedMandatorySkills": matched_mandatory,
            "seniorCandidates": senior_candidates
        },
        "penaltyDistribution": {
            "careerGapsDetected": career_gap,
            "missingCoreSkills": missing_skills,
            "belowScoreThreshold": below_threshold
        }
    }

def create_live_summary(job_id: str, job: Dict[str, Any], started_at: float) -> Dict[str, Any]:

    import datetime
    started_str = datetime.datetime.fromtimestamp(started_at).isoformat()
    elapsed = time.time() - started_at
    total_evaluated = job["processed"] + job["skipped"]
    throughput = total_evaluated / elapsed if elapsed > 0 else 0.0
    return {
        "runId": job_id,
        "status": job["status"], # running | queued | failed
        "progress": job.get("progress", 0.0),
        "stage": job.get("stage", "Validation"),
        "logs": job.get("logs", []),
        "startedAt": started_str,
        "finishedAt": "N/A",
        "totalCandidates": job["total"],
        "processedCandidates": total_evaluated,
        "validCandidates": job["processed"],
        "invalidCandidates": job["skipped"],
        "topK": job["top_k"],
        "peakScore": 0.0,
        "averageScore": 0.0,
        "runtime": round(elapsed, 2),
        "peakMemory": round(job.get("memory", 0.0), 2),
        "throughput": round(throughput, 1),
        "rankedCandidates": [],
        "exportedCandidates": 0,
        "histogram": [0] * 10,
        "tierDistribution": {
            "excellent": 0,
            "good": 0,
            "fair": 0,
            "disqualified": 0
        },
        "bonusDistribution": {
            "activeJobSeekers": 0,
            "matchedMandatorySkills": 0,
            "seniorCandidates": 0
        },
        "penaltyDistribution": {
            "careerGapsDetected": 0,
            "missingCoreSkills": 0,
            "belowScoreThreshold": 0
        }
    }

def _pipeline_worker_in_process(job_id: str):
    job = job_manager.get_job(job_id)
    if not job:
        return
        
    candidates_path = job["candidates_path"]
    jd_path = job["jd_path"]
    output_path = job["output_path"]
    top_k = job["top_k"]

    start = time.time()
    
    import tracemalloc
    if not tracemalloc.is_tracing():
        tracemalloc.start()
    
    stages_logged = set()
    validated_milestones_logged = set()
    
    def on_progress(processed: int, total: int, force_stage: str = None, force_complete: bool = False, skipped: int = 0):
        import time
        time.sleep(0.01) # Yield GIL to prevent event loop starvation
        
        elapsed = time.time() - start
        speed = processed / elapsed if elapsed > 0 else 0.0
        
        _, peak_mem = tracemalloc.get_traced_memory()
        memory = peak_mem / 1024 / 1024
        
        if speed > 0 and not force_complete:
            remaining_secs = max(0, (total - processed) / speed)
            m = int(remaining_secs // 60)
            s = int(remaining_secs % 60)
            eta = f"{m:02d}:{s:02d}"
        else:
            eta = "00:00" if force_complete else "calculating..."
            
        progress = (processed / total * 100.0) if total > 0 else 0.0
        if force_complete:
            progress = 100.0
            
        if force_stage:
            stage = force_stage
        else:
            if progress < 20:
                stage = "Validation"
            elif progress < 45:
                stage = "Feature Engineering"
            elif progress < 75:
                stage = "Semantic Match"
            elif progress < 98:
                stage = "Ranking"
            else:
                stage = "Export"
                
        log_message = None
        
        # Log validation milestones every 5000 candidates
        milestone = (processed // 5000) * 5000
        if milestone > 0 and milestone not in validated_milestones_logged and processed >= milestone:
            log_message = f"Validated {milestone}"
            validated_milestones_logged.add(milestone)
            
        # Log stage transitions
        if stage == "Feature Engineering" and "Feature Engineering" not in stages_logged:
            log_message = "Building embeddings..."
            stages_logged.add("Feature Engineering")
        elif stage == "Semantic Match" and "Semantic Match" not in stages_logged:
            log_message = "Semantic matching..."
            stages_logged.add("Semantic Match")
        elif stage == "Ranking" and "Ranking" not in stages_logged:
            log_message = "Ranking..."
            stages_logged.add("Ranking")
        elif force_complete and "complete" not in stages_logged:
            log_message = "Export completed."
            stages_logged.add("complete")
            
        job_manager.update_progress(
            job_id=job_id,
            processed=processed,
            total=total,
            speed=speed,
            memory=memory,
            elapsed=elapsed,
            eta=eta,
            stage=stage,
            log_message=log_message,
            skipped=skipped
        )

    job_manager.update_job(
        job_id,
        status="running",
        stage="Validation",
        logs=["Loading candidates..."]
    )

    try:
        total = 0
        try:
            with open(candidates_path, "rb") as f:
                total = sum(1 for _ in f)
        except Exception:
            pass
        
        # Load JD
        jd = load_jd(jd_path)

        # Run pipeline
        top_k_results = orchestrator.run(candidates_path, jd, top_k, total_count=total, on_progress=on_progress)
        
        # Save output
        csv_writer = CSVWriter(output_path)
        csv_writer.write(top_k_results)
        
        # Cache results for fast serving
        job_manager.set_result(job_id, top_k_results)

        if tracemalloc.is_tracing():
            tracemalloc.stop()
        job_manager.update_job(job_id, status="complete")
        on_progress(processed=total, total=total, force_stage="Export", force_complete=True, skipped=job["skipped"])

        # Generate atomic final summary
        updated_job = job_manager.get_job(job_id)
        summary = compute_run_summary(job_id, updated_job, top_k_results, start, time.time())
        global latest_run_summary
        latest_run_summary = summary

    except Exception as exc:
        traceback.print_exc()
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        job_manager.update_job(job_id, status="failed", error=str(exc))


@app.post("/pipeline/run", tags=["Pipeline"])
def start_pipeline(
    candidates_path: str = Form(...),
    jd_path:         str = Form(...),
    top_k:           int = Form(100),
) -> Dict[str, str]:
    """
    Starts the ranking pipeline asynchronously.
    Returns a job_id to poll for progress.
    """
    if not Path(candidates_path).exists():
        raise HTTPException(status_code=400, detail=f"candidates_path not found: {candidates_path}")
    if not Path(jd_path).exists():
        raise HTTPException(status_code=400, detail=f"jd_path not found: {jd_path}")

    global latest_run_summary
    latest_run_summary = None

    job_id = job_manager.create_job(candidates_path, jd_path, str(OUTPUT_DIR / f"submission_{uuid.uuid4().hex}.csv"), top_k)

    worker_pool.submit(_pipeline_worker_in_process, job_id)

    logger.info(f"Pipeline job started in pool: {job_id}")
    return {"job_id": job_id}


@app.get("/pipeline/run-summary/latest", tags=["Pipeline"])
def get_latest_run_summary() -> Optional[Dict[str, Any]]:
    """Returns the latest completed run summary (or None if none exists/cleared)."""
    return latest_run_summary


@app.get("/pipeline/run-summary/{job_id}", tags=["Pipeline"])
def get_run_summary(job_id: str) -> Dict[str, Any]:
    """Returns the live or final RunSummary for a specific job."""
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
        
    if job["status"] == "complete":
        if latest_run_summary and latest_run_summary["runId"] == job_id:
            return latest_run_summary
            
        results = job_manager.get_result(job_id)
        if results is not None:
            started_at = time.time() - job["elapsed"]
            return compute_run_summary(job_id, job, results, started_at, started_at + job["elapsed"])
            
    # For queued/running/failed, return live summary
    started_at = time.time() - job["elapsed"]
    summary = create_live_summary(job_id, job, started_at)
    if job["status"] == "failed":
        summary["status"] = "failed"
        summary["error"] = job.get("error")
    return summary


@app.get("/pipeline/status/{job_id}", tags=["Pipeline"], response_model=JobStatus)
def get_pipeline_status(job_id: str) -> JobStatus:
    """Returns the current execution status for a pipeline job."""
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    return JobStatus(
        status       = job["status"],
        processed    = job["processed"],
        total        = job["total"],
        progress     = job["progress"],
        speed        = job["speed"],
        memory       = job["memory"],
        elapsed      = job["elapsed"],
        elapsed_time = job["elapsed"],
        memory_mb    = job["memory"],
        eta          = job["eta"],
        stage        = job["stage"],
        logs         = job["logs"],
        error        = job.get("error"),
    )


@app.get("/pipeline/jobs", tags=["Pipeline"])
def list_jobs() -> List[Dict[str, Any]]:
    """Returns a summary list of all known pipeline jobs."""
    with job_manager.lock:
        return [
            {
                "job_id":   jid,
                "status":   j["status"],
                "progress": j["progress"],
            }
            for jid, j in job_manager.jobs.items()
        ]


# ════════════════════════════════════════════════════════════════════════════
# RESULTS
# ════════════════════════════════════════════════════════════════════════════

def _parse_csv(path: str) -> List[Dict[str, Any]]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                row["score"] = float(row.get("score", 0))
                row["rank"]  = int(row.get("rank", 0))
            except ValueError:
                pass
            rows.append(row)
    return rows


@app.get("/results/{job_id}", tags=["Results"])
def get_results(job_id: str, limit: int = 1000, offset: int = 0) -> Dict[str, Any]:
    """
    Returns ranked results for a completed job.
    Supports pagination via limit/offset.
    """
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
    if job["status"] != "complete":
        raise HTTPException(status_code=409, detail=f"Job is not complete yet. Status: {job['status']}")

    cached_results = job_manager.get_result(job_id)
    if cached_results is not None:
        rows = []
        for rank_idx, (ranking, explanation) in enumerate(cached_results, start=1):
            ev = explanation.evidence
            reasoning_str = explanation.strengths_explanation
            if explanation.gaps_explanation:
                reasoning_str += " " + explanation.gaps_explanation
            rows.append({
                "candidate_id": ranking.candidate_id,
                "rank": rank_idx,
                "score": float(f"{ranking.final_score:.3f}"),
                "reasoning": reasoning_str,
                # Ranking fields
                "confidence": round(ranking.confidence_score * 100, 1),
                "is_qualified": ranking.is_qualified,
                # Separate explanation sentences
                "strengths_explanation": explanation.strengths_explanation or "N/A",
                "gaps_explanation": explanation.gaps_explanation or "N/A",
                # Evidence fields
                "total_years_experience": ev.total_years_experience,
                "matched_mandatory_skills": ev.matched_mandatory_skills,
                "matched_preferred_skills": ev.matched_preferred_skills,
                "missing_mandatory_skills": ev.missing_mandatory_skills,
                "has_career_gap": ev.has_career_gap,
                "is_actively_looking": ev.is_actively_looking,
                "strongest_matching_requirement": ev.strongest_matching_requirement or "N/A",
                "top_missing_requirement": ev.top_missing_requirement or "N/A",
            })
    else:
        output_path = job["output_path"]
        if not Path(output_path).exists():
            raise HTTPException(status_code=404, detail="Output file not found.")
        rows = _parse_csv(output_path)
        
    total = len(rows)
    page  = rows[offset : offset + limit]

    return {"total": total, "offset": offset, "limit": limit, "results": page}


@app.get("/results/{job_id}/download", tags=["Results"])
def download_results(job_id: str) -> FileResponse:
    """Downloads the final submission CSV for a completed job."""
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
    if job["status"] != "complete":
        raise HTTPException(status_code=409, detail="Job is not complete yet.")

    output_path = job["output_path"]
    if not Path(output_path).exists():
        raise HTTPException(status_code=404, detail="Output CSV not found.")

    return FileResponse(
        path=output_path,
        media_type="text/csv",
        filename="final_submission.csv",
    )


@app.get("/results/{job_id}/analytics", tags=["Results"])
def get_analytics(job_id: str) -> Dict[str, Any]:
    """Returns aggregated analytics for a completed job's results."""
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
    if job["status"] != "complete":
        raise HTTPException(status_code=409, detail="Job is not complete yet.")

    cached_results = job_manager.get_result(job_id)
    if cached_results is not None:
        scores = [r.score if hasattr(r, "score") else r["score"] for r in cached_results]
    else:
        rows = _parse_csv(job["output_path"])
        scores = [r["score"] for r in rows]

    if not scores:
        return {"error": "No results found."}

    return {
        "total_candidates": len(scores),
        "top_score":        max(scores),
        "min_score":        min(scores),
        "avg_score":        sum(scores) / len(scores),
        "excellent":        sum(1 for s in scores if s >= 80),
        "good":             sum(1 for s in scores if 65 <= s < 80),
        "fair":             sum(1 for s in scores if 50 <= s < 65),
        "disqualified":     sum(1 for s in scores if s < 50),
        "score_distribution": scores,
    }


# ════════════════════════════════════════════════════════════════════════════
# SYSTEM
# ════════════════════════════════════════════════════════════════════════════

@app.get("/system/config", tags=["System"])
def get_system_config() -> Dict[str, Any]:
    """Returns the active system configuration (non-sensitive fields)."""
    return {
        "version":    "2.0.0",
        "output_dir": str(OUTPUT_DIR),
        "data_dir":   str(DATA_DIR),
        "top_k_default": 100,
    }
