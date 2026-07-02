# Redrob AI Recruiter

A modern, high-performance, AI-powered candidate ranking and intelligence platform built for the **India.Runs x Redrob Challenge**.

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![Vite](https://img.shields.io/badge/Vite-B73BFE?style=for-the-badge&logo=vite&logoColor=FFD62B)](https://vite.dev)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

---

## 📌 Project Overview

### The Business Problem
Recruiters today face a massive volume of candidate profiles for every single job posting. Manual screening of thousands of resumes is slow, highly prone to cognitive fatigue, and inconsistent. Typical applicant tracking systems (ATS) rely on basic keyword matching, ignoring candidate availability, interview attendance history, career tenure stability, and complex semantic intersections between the resume and the Job Description.

### The Solution: Redrob AI Recruiter
**Redrob AI Recruiter** is a production-ready, streaming candidate discovery and ranking system. It processes candidates of arbitrary size (tested up to **100,000+ candidates**) via a high-throughput, low-latency streaming pipeline. The platform extracts core candidate features, evaluates semantic similarity against job requirements using embedding models, processes penalty and bonus rules, and produces a highly reliable, deterministic ranking with explainable candidate insights for recruiters.

---

## ✨ Key Features

* 🏆 **AI Candidate Ranking**: Automated, multi-criteria evaluation of candidates using weighted features.
* 🧠 **Semantic JD Matching**: Embedding-based semantic cosine similarity matching of candidate experience summaries against job role requirements.
* 📂 **Candidate Parsing**: Automated streaming ingestion and feature extraction from candidates.
* ⚙️ **Feature Engineering**: Modular feature vector builder calculating profiles, career histories, skill densities, and engagement metrics.
* ⚖️ **Hybrid Scoring**: Blended weighted aggregation of raw features and semantic vectors.
* 💬 **Explainable Ranking (Explainability)**: Deterministic, anti-hallucination rule-based text generator producing readable strengths and gaps summaries for each candidate.
* 📊 **Analytics Dashboard**: Dynamic metrics showing peak score, average score, and total evaluated counts.
* 🗺️ **Architecture Visualization**: Explorable, interactive accordion-style view detailing system modules (loader, validator, feature builder, semantic match, scoring, export).
* 📈 **Live Pipeline Progress**: real-time monitor displaying throughput speed, memory footprints, active log streams, stage milestones, and completion logs.
* 💾 **CSV Export**: High-performance CSV generator exporting exactly $K$ qualified candidates.
* 🔍 **Top-K Heap Ranking**: Min-Heap algorithm allowing only the top-$K$ candidates to exist in memory during streaming, eliminating memory leaks.
* 📱 **Responsive Dashboard & Interactive Charts**: Sleek, glassmorphism UI presenting score distribution histograms and rank-score curves.
* 💡 **Candidate Insights**: Details panel rendering contact details, career tenure history, matched/missing mandatory and preferred skills.

---

## 🔄 System Workflow

The pipeline executes candidates sequentially, minimizing memory footprints:

```
    Job Description Upload (DOCX/TXT/JSON)
                    ↓
   Candidate Dataset Upload (JSON/JSONL)
                    ↓
             1. Validation
     (Schema validation & corruption check)
                    ↓
         2. Feature Engineering
  (Skill extraction, experience normalizer, tenure)
                    ↓
          3. Semantic Matching
(Embedding vector cosine similarity calculation)
                    ↓
            4. Hybrid Scoring
    (Blended weights of features and semantics)
                    ↓
         5. Modifiers, Rules & Heap
      (Bonus/Penalty evaluations & Top-K Heap)
                    ↓
         6. Explainability Generation
      (Strengths/gaps text & anti-hallucination)
                    ↓
             7. Analytics
  (Tier breakdown & histogram calculations)
                    ↓
             8. CSV Export
        (Exactly Top-K CSV rows)
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                FRONTEND                                 │
│  ┌───────────┐   ┌──────────────┐   ┌───────────┐   ┌────────────────┐  │
│  │ Dashboard │   │ Live Progress│   │  Results  │   │  Architecture  │  │
│  └───────────┘   └──────────────┘   └───────────┘   └────────────────┘  │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ REST APIs
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                              BACKEND API                                │
│                     ┌──────────────────────────────┐                    │
│                     │       FastAPI (uvicorn)      │                    │
│                     └──────────────┬───────────────┘                    │
└────────────────────────────────────┼────────────────────────────────────┘
                                     │ Orchestrator Ingestion
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           RANKING ENGINE CORES                          │
│  ┌───────────────┐   ┌─────────────────┐   ┌──────────────────────────┐  │
│  │   Validator   │   │ Feature Builder │   │    Semantic Cosine       │  │
│  └───────────────┘   └─────────────────┘   └──────────────────────────┘  │
│  ┌───────────────┐   ┌─────────────────┐   ┌──────────────────────────┐  │
│  │   Score Blending│   │ Modifier Engine │   │   Top-K Min-Heap Heap    │  │
│  └───────────────┘   └─────────────────┘   └──────────────────────────┘  │
│  ┌─────────────────────────────────────┐   ┌──────────────────────────┐  │
│  │     Anti-Hallucination Explain      │   │    Checkpoint Recovery   │  │
│  └─────────────────────────────────────┘   └──────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

* **Frontend Architecture**: Modern Single-Page Application (SPA) built using React, TypeScript, and Vite. Implements a responsive sidebar, glassmorphic layout elements, custom SVG charts, and interactive candidate details modals.
* **Backend Architecture**: Scalable Python service utilizing FastAPI and a dedicated process worker pool. Designed as a streaming pipelines orchestrator that avoids loading the entire candidate list into RAM.
* **Data Flow**: Handled through a unified `RunSummary` data structure. All metrics showing up on the Dashboard, Live Progress, Results, and Analytics tabs are read dynamically from this single source of truth returned by the backend.
* **Ranking Pipeline**: Employs an active Min-Heap `TopKOptimizer` that pushes candidates one-by-one. When the heap exceeds size $K$, the candidate with the lowest score is popped out.

---

## 💻 Tech Stack

### Frontend
* **Core**: React 18, TypeScript, ES6 Modules
* **Styling**: Vanilla CSS, Flexbox, CSS Grid, Glassmorphism
* **Icons**: Lucide Icons
* **Build tool**: Vite 5

### Backend
* **Core Framework**: FastAPI, Pydantic v2
* **Server Runner**: Uvicorn (standard ASGI server)
* **Concurrency**: ThreadPoolExecutor

### AI/ML
* **Embeddings**: Sentence-Transformer providers (mocked for fast processing on target systems)
* **Vector Similarity**: Cosine Similarity

### Visualization & Utilities
* **Charts**: SVG-based responsive line charts & bar charts
* **Document Parser**: `python-docx`
* **Config manager**: PyYAML

---

## 📁 Folder Structure

```
redrob-ai-ranker/
├── api/
│   └── server.py          # FastAPI HTTP endpoints and RunSummary caching
├── config/
│   └── ranking.yaml       # Subsystem fallbacks
├── redrob/
│   ├── core/
│   │   ├── checkpoint.py  # Checkpoint recovery manager
│   │   ├── logger.py      # Standard system logging
│   │   └── top_k.py       # Min-Heap Top-K optimizer implementation
│   ├── models/
│   │   ├── features.py    # FeatureVector schemas
│   │   ├── jd.py          # Job Description schemas
│   │   └── ranking.py     # Score result models
│   ├── services/
│   │   ├── explainability/# Strengths and gaps explanation generators
│   │   ├── features/      # Profile, career, education and skill feature builders
│   │   ├── intelligence/  # Feature parser & normalization pipeline
│   │   ├── ranking/       # score aggregators, modifiers, rules and tie breakers
│   │   └── validator.py   # Row scheme validation engine
│   └── app.py             # Container initialization
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.ts  # Unified API client & TypeScript interfaces
│   │   ├── components/    # Reusable MetricCard, ProgressCard, CandidateTable
│   │   ├── pages/         # Dashboard, Results, Analytics, Architecture, Candidates
│   │   ├── App.tsx        # Global page routing and active state manager
│   │   └── main.tsx       # Entry point
│   ├── tsconfig.json      # TypeScript options
│   └── package.json       # Node package manager configurations
├── config.yaml            # Global application config (weights, penalties, thresholds)
├── rank.py                # Command-Line Interface (CLI) entrypoint
├── requirements.txt       # Python environment dependencies
└── pyproject.toml         # Build setup and linter specifications
```

---

## ⚙️ Configuration

System parameters are configured in the root-level `config.yaml` file:

```yaml
# Blend ratios: final_score = (feature_score * feature_weight) + (semantic_score * semantic_weight)
semantic_weight: 0.60
feature_weight: 0.40

# Feature weights used by ScoreAggregator
weights:
  normalized_experience: 0.25
  normalized_tenure: 0.10
  skill_density: 0.25
  skill_assessment_ratio: 0.05
  availability_score: 0.10
  interview_attendance_rate: 0.15
  engagement_recency: 0.10

# Modifier values
penalties:
  career_gap: -5.0
  low_attendance: -10.0

bonuses:
  top_tier_education: 5.0
  active_job_seeker: 2.0

# Hard qualification thresholds
thresholds:
  minimum_confidence: 0.3
  minimum_score_to_qualify: 50.0
```

---

## 🚀 Installation & Setup

### Prerequisites
* Python 3.11 or later
* Node.js (v18.x or later) and npm

### 1. Clone the Repository
```bash
git clone https://github.com/example/redrob-ai-ranker.git
cd redrob-ai-ranker
```

### 2. Backend Environment Setup
Create a virtual environment and install dependencies:
```bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Frontend Environment Setup
Install Node modules inside the frontend folder:
```bash
cd frontend
npm install
cd ..
```

### 4. Running the Platform

#### Run the Backend Server
Start the Uvicorn server in your python terminal:
```bash
python -m uvicorn api.server:app --port 8000
```
API endpoints will be exposed at `http://127.0.0.1:8000`. The interactive Swagger UI docs are accessible at `http://127.0.0.1:8000/docs`.

#### Run the Frontend Dashboard
In a separate terminal tab, launch the Vite development server:
```bash
cd frontend
npm run dev
```
Open `http://localhost:3000` in your web browser to access the dashboard.

---

## 📖 Usage

### CLI Execution
To run candidate evaluation directly from the command line:
```bash
python rank.py \
  --candidates data/candidates.jsonl \
  --job data/job_description.docx \
  --output output/final_submission.csv \
  --top-k 100 \
  --config config.yaml
```

### Web Application Flow
1. **Upload Job Description**: Click "Select File" in the right-side configuration panel and select a `.docx`, `.txt` or `.json` file containing the JD.
2. **Upload Candidates Data**: Choose a `.json` or `.jsonl` candidates database.
3. **Select Top-K**: Adjust the slider (10 to 100) to select how many top candidates you want to export.
4. **Execute**: Click **"Run AI Ranking Pipeline"**. The UI will switch to the **Live Progress** monitor.
5. **Insights**: Browse detailed candidate scoring metrics, strengths, gaps, experience profiles, and contact credentials.
6. **Export**: Go to the **Export** tab or click the **Download CSV** action to fetch the output file.

---

## 📐 Ranking Methodology

The ranking engine computes a hybrid score based on both candidate feature matrices and semantic matching:

### 1. Feature Score Blending
Features extracted from candidates are normalized and combined by the `ScoreAggregator` using standard configured weights:

$$\text{FeatureScore} = \sum (\text{FeatureValue} \times \text{Weight})$$

This features score is blended with semantic matching cosine similarity ($S_{\text{semantic}}$) scaled from $[0, 100]$:

$$\text{BaselineScore} = (\text{FeatureScore} \times W_{\text{feature}}) + (S_{\text{semantic}} \times W_{\text{semantic}})$$

### 2. Penalty & Bonus Modifiers
Adjustments are applied post-aggregation based on candidate flags:
* 🔴 **Career Gaps**: Deducts score (default: `-5.0`) if candidate experience shows gaps.
* 🔴 **Low Attendance**: Deducts score (default: `-10.0`) if historical interview attendance is $< 50\%$.
* 🟢 **Active Seeker**: Adds score (default: `+2.0`) if candidate is actively seeking roles.
* 🟢 **Top Education**: Adds score (default: `+5.0`) if education fits key institute categories.

$$\text{FinalScore} = \text{BaselineScore} + \text{Bonuses} - \text{Penalties}$$

### 3. Hard Rules Qualification
Candidates are evaluated by the `RuleEvaluator` against minimum thresholds:
* Disqualified if $\text{FinalScore} < \text{minimum\_score\_to\_qualify}$ (default: `50.0`).

### 4. Explainability Model
A deterministic anti-hallucination parser takes the candidate evidence and formats a concise overview containing:
* Candidate strengths matching the requirements.
* Core gaps (e.g. missing skills or tenure gaps).
* Cross-referenced verification tags ensuring generated text strictly matches raw data.

---

## 📈 Analytics & Dashboard

The Analytics tab compiles real-time distributions directly from the active run:
* **Score Distribution**: A 10-point band histogram classifying candidates from `0-9` to `90-100`.
* **Rank vs Score**: A curve mapping scores across candidates sorted descending by rank, revealing the talent density slope.
* **Score Tier Distribution**: Breaks down applicants into:
  * **Excellent (≥80)**
  * **Good (65–79)**
  * **Fair (50–64)**
  * **Disqualified (<50)**
* **Signal Metrics**: Displays counts of candidates affected by missing core skills, career gaps, active job seeking, or senior experience levels.

---

## ⚡ Performance & Scalability

The application incorporates several architectural optimizations:
1. **Streaming Parsing**: Streams candidates line-by-line from JSONL files instead of loading everything into memory.
2. **Memory Recycling**: Explicitly drops intermediary `CandidateIntelligence` objects, leaving only compact heap entries during runs.
3. **Heap-Based Top-K**: Minimizes memory usage using an active Heap class that caps size at $K$.
4. **Gil Yielding**: Employs fine-grained sleeps (`time.sleep(0.01)`) in progress callbacks to yield control back to the event loop, ensuring FastAPI remains highly responsive.
5. **Atomic Summary Invalidation**: Atomic updates of `RunSummary` ensure zero stale caches and thread-safe data synchronization.

---

## 🖼️ Screenshots (UI Layout Placeholders)

Here is the visual structure of the primary pages:

### Dashboard
![Dashboard View](https://raw.githubusercontent.com/example/redrob-ai-ranker/main/docs/placeholders/dashboard.png)
*Renders active KPI cards (Candidates, Runtime, Memory), live timeline progress, inputs panel, and top candidate table.*

### Live Progress
![Live Progress Monitor](https://raw.githubusercontent.com/example/redrob-ai-ranker/main/docs/placeholders/live_progress.png)
*Provides a scrolling console showing throughput speed, elapsed counters, and execution log records.*

### Results Explorer
![Results Explorer](https://raw.githubusercontent.com/example/redrob-ai-ranker/main/docs/placeholders/results.png)
*Table layout featuring candidate rankings, scores, and an expandable panel with detailed strengths, gaps, experience profiles, and contact cards.*

### Analytics Page
![Analytics Charts](https://raw.githubusercontent.com/example/redrob-ai-ranker/main/docs/placeholders/analytics.png)
*Score histograms, rank curves, tier progress bars, and bonus/penalty distribution charts.*

### Architecture View
![Architecture Accordions](https://raw.githubusercontent.com/example/redrob-ai-ranker/main/docs/placeholders/architecture.png)
*Interactive accordions expanding to outline the internal details of the ranking pipeline.*

---

## 🔌 API Reference

### 1. Upload Job Description
* **Endpoint**: `POST /upload/jd`
* **Format**: `multipart/form-data`
* **Response**:
```json
{
  "filename": "job_description.docx",
  "saved_path": "data/job_description.docx",
  "size_bytes": "40243"
}
```

### 2. Upload Candidates Database
* **Endpoint**: `POST /upload/candidates`
* **Format**: `multipart/form-data`
* **Response**:
```json
{
  "filename": "candidates.jsonl",
  "saved_path": "data/candidates.jsonl",
  "size_bytes": "487265112",
  "line_count": "100000"
}
```

### 3. Start Pipeline Execution
* **Endpoint**: `POST /pipeline/run`
* **Parameters**: `candidates_path` (str), `jd_path` (str), `top_k` (int)
* **Response**:
```json
{
  "job_id": "9a38f32c10b04e6eb942f7c00e1293fb"
}
```

### 4. Fetch Run Summary
* **Endpoint**: `GET /pipeline/run-summary/{job_id}`
* **Response**:
```json
{
  "runId": "9a38f32c10b04e6eb942f7c00e1293fb",
  "status": "complete",
  "progress": 100.0,
  "stage": "Export",
  "totalCandidates": 100000,
  "processedCandidates": 100000,
  "validCandidates": 100000,
  "invalidCandidates": 0,
  "topK": 100,
  "peakScore": 89.63,
  "averageScore": 75.48,
  "runtime": 774.2,
  "peakMemory": 1.97,
  "throughput": 129.2,
  "rankedCandidates": [
    {
      "rank": 1,
      "candidate_id": "CAND_0060832",
      "score": 89.63,
      "confidence": 90.0,
      "is_qualified": true,
      "status": "Qualified",
      "reasoning": "Strong match with mandatory tech requirements.",
      "strengths_explanation": "Strong match with mandatory tech requirements.",
      "gaps_explanation": "N/A"
    }
  ]
}
```

---

## 🛡️ Challenges Solved

1. **Large Scale Streaming**: Processing 100,000+ candidates concurrently would quickly trigger Out-Of-Memory (OOM) faults. By structuring the pipeline as a streaming iterator combined with a capped heap `TopKOptimizer`, memory usage is kept under **2 MB** regardless of dataset size.
2. **Unified Data Synchronization**: Stats showing up in different tabs of typical React apps often get out of sync. Solving this by serving a single atomic `RunSummaryResponse` from the backend guarantees 100% data consistency.
3. **Anti-Hallucination Guard**: Automated NLP generators can hallucinate candidate properties. Implemented strict data validator structures that cross-reference generated strings against raw fields before rendering.

---

## 🔮 Future Scope
* **Vector Database Integration**: Adding systems like Qdrant/Milvus to query historical candidates rapidly.
* **LLM Reasoning**: Incorporating local Llama models to build conversational query chats for recruiters.
* **Resume Parsing**: Direct ingestion of PDF/DOCX candidate resumes.

---

## 👥 Contributors
* **Hackathon Team Redrob** - India.Runs x Redrob Challenge

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
