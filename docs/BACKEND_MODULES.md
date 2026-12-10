# reBorn_i — Backend Services, Configuration & Utilities Reference

This document details all backend modules under `app/services/`, `app/config/`, and `app/utils/`.

---

## 1. Service Modules (`app/services/`)

### Module A — Resume Processor (`app/services/resume_processor.py`)
Parses uploaded PDF resumes into a validated `StructuredResume` model.

- **PDF Extraction (`extract_text_from_pdf`)**: Dual-strategy pipeline — primary extraction via `pdfplumber`, automatic fallback to `PyPDF2.PdfReader`. Empty or unreadable streams raise `CorruptedFileError` or `PDFExtractionError`.
- **Text Cleaning (`clean_extracted_text`)**: Runs `sanitize_text()` to strip null bytes and collapse noisy whitespace.
- **Skill Extraction (`extract_skills`)**: Matches against `KNOWN_SKILLS` dictionary covering programming languages, frameworks, cloud/DevOps, databases, data/ML, tools, architecture, methodologies, and soft skills, tagging each with `ResumeSkill(name, category)`.
- **Experience Analysis**:
  - `extract_experience_years()`: Matches explicit year patterns (`YEAR_PATTERN`) and month-year date ranges (`DATE_RANGE_PATTERN`).
  - `estimate_experience_level()`: Uses job-title-contextual regexes (`EXPERIENCE_LEVEL_PATTERNS`) across `intern`, `junior`, `mid`, `senior`, and `lead` to prevent false positives such as `"Senior Secondary School"`.
- **Section & Entry Extraction**:
  - `extract_sections()`: Normalizes section headings via `_SECTION_ALIASES` and computes confidence scores (`ResumeSection`) including nested `_detect_sub_sections()`.
  - `extract_experience_entries()`, `extract_education_entries()`, `extract_certifications_list()`, `extract_contact_info()`.
- **Main Orchestrator**: `async def process_resume(pdf_content: bytes, filename: str) -> StructuredResume`.

---

### Module B — Universal Rejection Risk Engine (`app/services/rejection_engine.py`)
Deterministic, domain-aware 5-layer scoring engine. LLMs are strictly excluded from all scoring math.

#### Domain Auto-Detection (`detect_domain`)
Evaluates resume text, job description, extracted skills, and optional `job_title` across three signals:
```
Composite = 0.50 * keyword_cluster + 0.30 * role_title_heuristic + 0.20 * skill_list_fraction
```
- Routes to **`TECH_MODEL`** (`domain="Tech"`) or **`NON_TECH_MODEL`** (`domain="Non-Tech"`). Defaults to `Tech` (`confidence=0.5`) if both totals are `< 0.05`.

#### 5-Layer Scoring Formulae (Weights defined in `app/config/scoring_weights.py`)

**Layer Weights:**
- **`TechRejectionWeights` (`TECH_MODEL`)**:
  `Final_Risk = (0.30 × ATS) + (0.30 × Recruiter) + (0.20 × Market) + (0.10 × Grammar) + (0.10 × Formatting)`
- **`NonTechRejectionWeights` (`NON_TECH_MODEL`)**:
  `Final_Risk = (0.25 × ATS) + (0.35 × Recruiter) + (0.20 × Market) + (0.10 × Grammar) + (0.10 × Formatting)`

**Sub-Score Weights by Domain:**
| Layer | `TECH_MODEL` Sub-Weights | `NON_TECH_MODEL` Sub-Weights |
|---|---|---|
| **ATS Screening** | `0.45*technical_skill + 0.25*framework_match + 0.15*keyword + 0.15*exp` | `0.35*keyword + 0.25*tool_match + 0.20*achievement_density + 0.20*exp` |
| **Recruiter Eval** | `0.40*embedding_similarity + 0.30*impact + 0.20*maturity + 0.10*architecture_signal` | `0.35*embedding_similarity + 0.25*leadership + 0.25*outcome + 0.15*clarity` |
| **Market Comp** | `0.50*demand_alignment + 0.30*competition_alignment + 0.20*stability` | `0.40*demand_alignment + 0.30*certification_alignment + 0.30*competition` |
| **Grammar** (Universal) | `0.50*spelling + 0.30*grammar + 0.20*readability` | Same |
| **Formatting** (Universal) | `0.35*structure + 0.25*bullet + 0.20*density + 0.20*parse_stability` | Same |

- **Risk Classification (`_classify_risk_level`)**: `0–30%` Low, `30–50%` Moderate, `50–70%` High, `70–100%` Critical (also note `/analysis/list` summary helper in `routes.py` uses `<30` Low, `<55` Moderate, `<75` High, else Critical).
- **Post-Scoring Explanation (`generate_rejection_explanation`)**: Formats `REJECTION_EXPLANATION_PROMPT` and calls `call_llm_structured()`. Returns `None` gracefully if LLM is unavailable.

---

### Module C — Market Radar (`app/services/market_radar.py`)
Analyzes `data/job_market_dataset.json` (20 structured job listings across Tech, Fintech, Consulting, and Gaming; falls back to `_get_default_market_data()` with 15 listings if missing).

- `compute_skill_frequency()` & `compute_demand_index()` (`frequency / total_jobs`, `[0.0, 1.0]`).
- `compute_future_proof_score()`: Combines `MarketScoringWeights` (`0.40*current_demand + 0.35*growth_trend + 0.25*cross_industry`) to return `(future_proof_score, aligned_skills, missing_high_demand)`.
- Module-level cache (`_market_cache`, `_cache_timestamp`) respecting `MARKET_REFRESH_INTERVAL_HOURS` (default `24h`) unless `force_refresh=True`.

---

### Module D — Career Simulation (`app/services/career_simulation.py`)
Non-mutating "what-if" skill simulator (`run_career_simulation`):

- Validates at least one skill in `skills_to_add` or `skills_to_remove` (otherwise raises `SimulationError`).
- Runs `compute_rejection_risk()` for `before_metrics`.
- Uses `_modify_skills()` on a shallow copy (`list(original_skills)`) and `_build_simulated_resume_text()` to recompute `after_metrics`.
- Computes `risk_delta = round(after_metrics.risk_score - before_metrics.risk_score, 4)` (negative = risk reduction).
- Attempts optional `CAREER_SIMULATION_PROMPT` explanation via `call_llm_structured()` without failing if LLM is offline.

---

### Module E — Blueprint Generator (`app/services/blueprint_generator.py`)
Generates 30-day (`30_day`) and 90-day (`90_day`) career reinvention roadmaps.

- Sanitizes `target_role` with `check_prompt_injection()`.
- Formats `REINVENTION_BLUEPRINT_30_PROMPT` or `REINVENTION_BLUEPRINT_90_PROMPT` (`PROMPT_TEMPLATE_VERSION = "1.0.0"`).
- Validates LLM JSON output against `Blueprint30Response` or `Blueprint90Response` Pydantic schemas.
- `generate_blueprint_with_fallback()` automatically returns `_generate_fallback_plan()` (marked `_fallback: True`) on `LLMError` or `LLMResponseValidationError`.

---

### Module F — Hiring Pipeline Simulator (`app/services/hiring_pipeline.py`)
Purely deterministic multiplicative elimination simulator (`simulate_hiring_pipeline`).

1. `_validate_and_clamp()`: Validates required keys (`ATS_risk`, `Recruiter_risk`, `Market_risk`, `Grammar_risk`, `Formatting_risk`, `domain` in `{"TECH", "NON_TECH"}`) and clamps numeric inputs to `[0.0, 1.0]`.
2. `_compute_raw_survivals()`: `survival = 1.0 - risk`.
3. `_sequential_compounding()`:
   - `ATS_stage = ATS_raw`
   - `Recruiter_stage = ATS_stage * Recruiter_raw`
   - `Market_stage = Recruiter_stage * Market_raw`
   - `Final_Interview_Probability = Market_stage` (values `< 0.0001` clamped to `0.0`).
4. `_detect_bottlenecks()`: Identifies lowest (`primary_bottleneck_stage`) and second-lowest (`secondary_bottleneck_stage`) raw survival stage.
5. `_recommend_improvements()`: Flags targeted actions for any stage with raw survival `< 0.60`.
6. `_behavioral_guidance()` & `_confidence_interval()`: Tiered guidance (`>= 0.50`, `>= 0.30`, `>= 0.15`, `< 0.15`) and population-std variance bounds around `Final_Interview_Probability`.

---

### Module G — Payment Service (`app/services/payment.py`)
`PaymentService` manages Razorpay order persistence and Pro plan upgrades:

- `verify_razorpay_signature()`: HMAC-SHA256 digest of `"{order_id}|{payment_id}"` verified using constant-time `hmac.compare_digest()`.
- `create_payment_record()`: Persists pending `Payment` record (`amount = 900.0` paisa / ₹9 INR).
- `verify_and_upgrade_subscription()`:
  1. Verifies HMAC-SHA256 signature (supports `order_mock_` bypass only when `is_dev=True`).
  2. Looks up user-owned `Payment` record and validates `payment.amount == 900.0`.
  3. Idempotently returns `True` if `payment.status == "completed"`.
  4. Marks payment `completed`, sets `User.subscription_plan = "pro"` and updates/creates `Subscription` (`plan="pro"`, `status="active"`).

---

## 2. Configuration & Shared Utilities (`app/config/` & `app/utils/`)

| File | Key Exports & Purpose |
|---|---|
| `app/config/settings.py` | `Settings` (`BaseSettings`), `get_settings()` (`@lru_cache`). Normalizes `DEBUG`, rewrites `postgres://` / `postgresql://` to `postgresql+asyncpg://`, strips quotes from `GOOGLE_CLIENT_ID`/`SECRET`. |
| `app/config/scoring_weights.py` | Frozen dataclasses validating that weights sum to `1.0` (`__post_init__`), plus `ExperienceAlignmentConfig`. |
| `app/config/prompt_templates.py` | Version `1.0.0` prompts and `TEMPLATE_REGISTRY` (`rejection_explanation`, `blueprint_30`, `blueprint_90`, `career_simulation`). |
| `app/utils/database.py` | Lazy async engine (`get_engine()`), session dependency (`get_db()`), `init_db()`, `close_db()`, SQLite WAL PRAGMA listener. |
| `app/utils/embeddings.py` | `generate_embedding()`, `compute_cosine_similarity()`, `compute_similarity()` with dual `TTLCache` and pure-Python TF-IDF fallback. |
| `app/utils/llm_client.py` | `call_llm()` & `call_llm_structured()` using `AsyncOpenAI` (`response_format={"type": "json_object"}`) with `tenacity` exponential-backoff retries (`stop_after_attempt(3)`). |
| `app/utils/logging.py` | `structlog` config (`ConsoleRenderer` in dev, `JSONRenderer` in prod) with `sanitize_log_event` redacting `SENSITIVE_FIELDS`. |
| `app/utils/security.py` | `sanitize_text()`, `check_prompt_injection()` (12 compiled `INJECTION_PATTERNS`), `validate_upload_file()` (MIME, `.pdf`, size limit, `%PDF-` magic header). |
| `app/utils/exceptions.py` | `ReBornBaseError` and 14 typed domain exceptions. |
