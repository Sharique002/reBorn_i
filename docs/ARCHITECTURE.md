# reBorn_i — System Architecture & Engineering Design

**Tagline:** *Not a Resume Helper. From Rejection to Reinvention.*

---

## 1. Architectural Philosophy

reBorn_i is built around three core architectural principles:

1. **Determinism First:** All numeric scoring (`compute_rejection_risk`, `simulate_hiring_pipeline`, `run_career_simulation`, `compute_future_proof_score`) executes using deterministic, reproducible algorithms and centralized frozen dataclasses in `app/config/scoring_weights.py`. LLMs are never permitted to compute or modify scores.
2. **Post-Scoring LLM Explanation Layer:** OpenAI (`gpt-4o` via `app/utils/llm_client.py`) is used strictly after deterministic scoring to produce human-readable insights (`generate_rejection_explanation`, `CAREER_SIMULATION_PROMPT`) or structured 30/90-day plans (`blueprint_generator.py`).
3. **Graceful Degradation:** Every external dependency has a zero-crash fallback path:
   - **OpenAI Embeddings unavailable** (`embeddings.py`) → pure-Python TF-IDF keyword cosine similarity (`_keyword_similarity`).
   - **OpenAI Chat API unavailable** (`blueprint_generator.py`, `rejection_engine.py`, `career_simulation.py`) → deterministic template fallback plan (`_generate_fallback_plan`) or `explanation=None` while returning valid scores.
   - **Lightweight Charts** (`generate_risk_breakdown_chart`, `_generate_chart`) → return `None`; visualizations render client-side in React using `recharts` to keep the backend container slim.

---

## 2. Three-Tier System Topology

```mermaid
flowchart TB
    subgraph Client["Presentation Tier — React 18 + Vite + TypeScript (Vercel)"]
        UI["Pages & Components<br/>(TailwindCSS, Framer Motion, Recharts)"]
        State["AuthContext + SubscriptionProvider<br/>(Zustand useSubscriptionStore)"]
        API["Axios Client (src/api/client.ts)<br/>JWT Interceptor + 401 Redirect"]
        UI --> State --> API
    end

    subgraph Gateway["Application Tier — FastAPI Async (Render)"]
        Main["app/main.py<br/>CORS, Lifespan, Global Exception Handlers"]
        Routers["11 Modular APIRouters under /api/v1<br/>auth, resume, analysis, market, simulation,<br/>blueprint, hiring-pipeline, payment, subscription, applications, health"]
        Main --> Routers
    end

    subgraph Services["Service & Utility Layer"]
        S1["A: resume_processor.py<br/>(pdfplumber + PyPDF2)"]
        S2["B: rejection_engine.py<br/>(5-Layer Domain-Aware Engine)"]
        S3["C: market_radar.py<br/>(Demand Index + TTL Cache)"]
        S4["D: career_simulation.py<br/>(Immutable What-If Engine)"]
        S5["E: blueprint_generator.py<br/>(30/90-Day Plans + Fallback)"]
        S6["F: hiring_pipeline.py<br/>(Sequential Survival Math)"]
        S7["G: payment.py<br/>(Razorpay HMAC-SHA256)"]
        Utils["Utils: security.py, embeddings.py,<br/>llm_client.py, logging.py, exceptions.py"]
    end

    subgraph Data["Data & External Tier"]
        DB["SQLAlchemy 2.0 Async ORM<br/>SQLite WAL (Dev) / PostgreSQL asyncpg (Prod)"]
        Market["data/job_market_dataset.json"]
        Ext["External Services:<br/>Google GSI · OpenAI API · Razorpay"]
    end

    API -->|HTTPS JSON / Bearer JWT| Main
    Routers --> Services
    Services --> DB
    S3 --> Market
    Services --> Ext
```

---

## 3. Application Startup & Request Lifecycle (`app/main.py`)

### Entry Points
- `main.py` re-exports `app` from `app.main` for Render (`uvicorn main:app --host 0.0.0.0 --port $PORT`).
- `app/main.py` exposes `create_app()` which builds the FastAPI instance and registers:
  - **Lifespan (`lifespan`)**: Calls `setup_logging()` and `await init_db()` on startup (catching DB errors gracefully so health probes remain reachable), and `await close_db()` on shutdown.
  - **Docs availability**: `/docs` and `/redoc` are enabled when `ENVIRONMENT != "production"`, disabled in production.
  - **CORS Middleware**: Allows `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:3000`, `https://re-born-i.vercel.app`, configured `CORS_ORIGINS` / `FRONTEND_URL`, and `https://.*\.vercel\.app` preview deployments.
  - **Root Probes**: `GET /` and `GET /health` for Render/load-balancer health checks, plus `/api/v1/health`.

---

## 4. End-to-End Request Flows

### 4.1 Resume Upload & Processing Flow
```
PDF Upload -> validate_upload_file (MIME, .pdf extension, <= MAX_FILE_SIZE_MB, %PDF- header)
           -> extract_text_from_pdf (pdfplumber primary -> PyPDF2 fallback)
           -> clean_extracted_text & sanitize_text (null bytes, whitespace normalization)
           -> extract_sections, extract_skills (KNOWN_SKILLS), experience, education, contact
           -> Persist Resume row (status="processed", structured_data JSON, skills JSON)
```

### 4.2 Rejection Risk Analysis Flow
```
POST /api/v1/analysis/rejection-risk
  -> check_prompt_injection(job_description, job_title)
  -> Load processed Resume for current_user
  -> detect_domain() -> Tech (50% cluster + 30% title + 20% skills) vs Non-Tech
  -> Compute 5 Deterministic Layers (0.0 to 1.0 risk each):
       1. ATS Screening Risk
       2. Recruiter Evaluation Risk
       3. Market Competitiveness Risk
       4. Spelling & Grammar Risk
       5. Formatting & Structure Risk
  -> Combine with TECH_MODEL or NON_TECH_MODEL layer weights
  -> generate_rejection_explanation() via OpenAI (optional post-scoring)
  -> Persist RejectionAnalysis (analysis_reports table) & update Resume.resume_score / domain_type
```

### 4.3 Career What-If Simulation Flow
```
POST /api/v1/simulation/simulate
  -> Compute baseline risk on original resume skills & text
  -> _modify_skills() creates a shallow copy, applies skills_to_remove and skills_to_add
  -> _build_simulated_resume_text() appends added skills without mutating DB resume
  -> Recompute risk on simulated profile
  -> Calculate risk_delta = after.risk_score - before.risk_score (negative = improvement)
  -> Persist CareerSimulation snapshot
```

---

## 5. Exception Hierarchy & HTTP Mapping

All domain errors inherit from `ReBornBaseError` (`app/utils/exceptions.py`), containing `message` and `details`:

| Exception Class | Mapped HTTP Status | Raised By |
|---|---|---|
| `FileValidationError` | `400 Bad Request` | `app/utils/security.py` |
| `PromptInjectionError` | `400 Bad Request` | `app/utils/security.py` |
| `SimulationError` | `400 Bad Request` | `app/services/career_simulation.py` |
| `HiringPipelineError` | `400 Bad Request` | `app/services/hiring_pipeline.py` |
| `PaymentError` | `400 Bad Request` | `app/services/payment.py` |
| `CorruptedFileError` | `422 Unprocessable Entity` | `app/services/resume_processor.py` |
| `PDFExtractionError` | `422 Unprocessable Entity` | `app/services/resume_processor.py` |
| `ResumeProcessingError` | `422 Unprocessable Entity` | `app/services/resume_processor.py` |
| `LLMResponseValidationError` | `422 Unprocessable Entity` | `app/utils/llm_client.py`, `blueprint_generator.py` |
| `ScoringError` | `500 Internal Server Error` | `app/services/rejection_engine.py` |
| `MarketDataError` | `500 Internal Server Error` | `app/services/market_radar.py` |
| `LLMError` | `502 Bad Gateway` | `app/utils/llm_client.py` |
| `AuthenticationError` | `401` / `409` (Route-handled) | `app/api/auth.py` |
| `AuthorizationError` | `401` (Route-handled) | `app/api/auth.py` |

Unhandled non-domain exceptions are intercepted by `global_exception_handler` (`app/main.py`), logged server-side, and returned as a sanitized `500 InternalServerError` JSON payload without leaking stack traces.
