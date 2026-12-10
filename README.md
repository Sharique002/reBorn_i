# reBorn_i

**Not a Resume Helper. From Rejection to Reinvention.**

---

## What is reBorn_i?

reBorn_i is a **production-ready AI career reinvention platform** that transforms rejection into actionable intelligence. It combines **deterministic scoring** with an optional **LLM explanation layer** to deliver reproducible career analytics.

Upload your resume, paste a job description, and get:

- **5-Layer Rejection Risk Score** — deterministic, domain-aware (Tech vs Non-Tech)
- **Hiring Pipeline Survival Probability** — sequential elimination model
- **Market Intelligence** — real-time skill demand analysis
- **Career Simulation** — "what-if" skill modification impact
- **Reinvention Blueprints** — 30/90-day action plans
- **Interview Readiness** — preparation guidance
- **Application Tracking** — job application management
- **Subscription Upgrades** — access premium modules via seamless payment workflows

> [!IMPORTANT]
> **Key principle:** Scores are 100% deterministic. LLM is used *only* for human-readable explanations — never for computation. If the LLM is unavailable, scores remain fully valid.

---

## Table of Contents

1. [Documentation Index](#documentation-index)
2. [Architecture Overview](#architecture-overview)
3. [Tech Stack](#tech-stack)
4. [Core Modules](#core-modules)
5. [Rejection Risk Engine — Deep Dive](#rejection-risk-engine--deep-dive)
6. [Database & Optimizations](#database--optimizations)
7. [Payment Gateway & Subscription Flow](#payment-gateway--subscription-flow)
8. [Testing & Verification](#testing--verification)
9. [Project Structure](#project-structure)
10. [Quick Start](#quick-start)
11. [Environment Variables](#environment-variables)
12. [Google OAuth Setup](#google-oauth-setup)
13. [API Documentation](#api-documentation)
14. [Frontend Pages](#frontend-pages)
15. [Deployment](#deployment)
16. [Security Guidelines](#security-guidelines)
17. [Design Principles](#design-principles)
18. [License](#license)

---

## Documentation Index

Comprehensive project documentation lives under `docs/`:

- [System Architecture & Data Flows](docs/ARCHITECTURE.md)
- [Backend Services, Scoring Weights & Prompts](docs/BACKEND_MODULES.md)
- [REST API Reference](docs/API_REFERENCE.md)
- [Database Schema & Alembic Migrations](docs/DATABASE_SCHEMA.md)
- [Frontend Architecture & UI Guide](docs/FRONTEND_GUIDE.md)
- [Deployment, Google OAuth & Security](docs/DEPLOYMENT_AND_SECURITY.md)

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Frontend (React + TypeScript)                    │
│  Vite · TailwindCSS · Framer Motion · Recharts · React Router       │
│  Deployed on: Vercel (https://re-born-i.vercel.app)                 │
├─────────────────────────────────────────────────────────────────────┤
│                     API Gateway (FastAPI async)                      │
│  /auth · /resume · /analysis · /market · /simulation · /blueprint   │
│  /hiring-pipeline · /payment · /subscription · /applications · /health │
│  Deployed on: Render (https://reborn-i-bxz3.onrender.com)          │
├─────────────────────────────────────────────────────────────────────┤
│                        Service Layer                                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ Resume   │ │Rejection │ │ Market   │ │ Career   │ │Blueprint │  │
│  │Processor │ │ Engine   │ │ Radar    │ │Simulation│ │Generator │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                            │
│  │ Hiring   │ │ Payment  │ │ Sub      │                            │
│  │ Pipeline │ │ Service  │ │ Manager  │                            │
│  └──────────┘ └──────────┘ └──────────┘                            │
├─────────────────────────────────────────────────────────────────────┤
│                      Shared Utilities                               │
│  embeddings · llm_client · security · logging · exceptions          │
├─────────────────────────────────────────────────────────────────────┤
│                       Data Layer                                    │
│  SQLAlchemy 2.0 (async) → PostgreSQL (prod) / SQLite (dev)          │
│  OpenAI Embeddings API (with keyword-based fallback)                │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| **FastAPI** | Async web framework with auto-generated OpenAPI docs |
| **SQLAlchemy 2.0** | Async ORM with `Mapped` type annotations and connection events |
| **PostgreSQL / SQLite** | Production (asyncpg) / Development (aiosqlite) with optimization pragmas |
| **Pydantic v2** | Request/response validation and settings management |
| **OpenAI API** | Embeddings (text-embedding-3-small) + LLM explanations (gpt-4o) |
| **structlog** | Structured JSON logging with PII sanitization |
| **python-jose** | JWT token creation and validation |
| **passlib + bcrypt** | Password hashing |
| **google-auth** | Google OAuth ID token verification |
| **tenacity** | Retry logic with exponential backoff |
| **pdfplumber + PyPDF2** | Dual-strategy PDF text extraction |
| **Razorpay** | Payment processing for subscription upgrades with mock bypass |

### Frontend
| Technology | Purpose |
|---|---|
| **React 18** | Component-driven UI development |
| **TypeScript** | Type-safe front-end engineering |
| **Vite** | Modern, ultra-fast frontend build tooling |
| **TailwindCSS** | Clean styling and UI consistency |
| **Framer Motion** | Micro-animations, sliding panels, and page transition effects |
| **Recharts** | Interactive data and pipeline analytics charts |
| **React Router v7** | Single-page application routing |
| **Axios** | HTTP request library with authentication and JWT interceptors |
| **Zustand** | Centralized auth and subscription global state management |
| **Lucide React** | Clean vector iconography |

---

## Core Modules

### Module A — Resume Processor ([resume_processor.py](app/services/resume_processor.py))
- Dual-strategy PDF extraction (pdfplumber primary, PyPDF2 fallback)
- Skill extraction via keyword matching against 100+ known skills
- Experience year detection and level estimation (intern → lead)
- Section extraction (education, experience, skills, projects, certifications)
- Contact information extraction (email, phone, LinkedIn)

### Module B — Universal Rejection Risk Engine ([rejection_engine.py](app/services/rejection_engine.py))
- **Domain-aware** 5-layer deterministic risk scoring
- Auto-detects **Tech** vs **Non-Tech** domain using keyword clusters (50%), role title heuristics (30%), skill analysis (20%)
- Applies domain-specific scoring model (`TECH_MODEL` or `NON_TECH_MODEL`)
- **5 Risk Layers:** ATS → Recruiter → Market → Grammar → Formatting
- Risk classification: 0–30% Low, 30–50% Moderate, 50–70% High, 70–100% Critical
- LLM used **only** for post-scoring explanation

### Module C — Market Radar ([market_radar.py](app/services/market_radar.py))
- Skill frequency analysis across job market dataset (`data/job_market_dataset.json`, 20 listings)
- Demand index with growth trend weighting
- Future-proof scoring (cross-industry transferability)
- Module-level caching with configurable refresh interval

### Module D — Career Simulation ([career_simulation.py](app/services/career_simulation.py))
- Before/after comparison via copy-based skill modification
- Computes `risk_delta` = after.risk − before.risk (negative indicates improvement)
- **Guarantees original resume data is never mutated**

### Module E — Blueprint Generator ([blueprint_generator.py](app/services/blueprint_generator.py))
- LLM-powered 30-day and 90-day action plans
- Pydantic schema validation of LLM responses (`Blueprint30Response` / `Blueprint90Response`)
- Template-based fallback when LLM is unavailable

### Module F — Hiring Pipeline Simulator ([hiring_pipeline.py](app/services/hiring_pipeline.py))
- Sequential stage-wise survival probability (ATS → Recruiter → Market)
- Multiplicative compounding model
- Bottleneck detection with stage-specific diagnosis
- Behavioral guidance tiers based on final probability

### Module G — Payment Service ([payment.py](app/services/payment.py))
- Razorpay integration with constant-time HMAC-SHA256 signature verification
- Idempotent payment processing with amount validation (₹9 / 900 paise)
- Subscription upgrade (free → pro) synchronized across `users` and `subscriptions` tables

---

## Rejection Risk Engine — Deep Dive

### Domain Detection
```
Composite Score = 0.50 × keyword_cluster + 0.30 × title_heuristic + 0.20 × skill_analysis
```

### Scoring Models

**TECH_MODEL:**
```
Final_Risk = (0.30 × ATS) + (0.30 × Recruiter) + (0.20 × Market) + (0.10 × Grammar) + (0.10 × Formatting)
```

**NON_TECH_MODEL:**
```
Final_Risk = (0.25 × ATS) + (0.35 × Recruiter) + (0.20 × Market) + (0.10 × Grammar) + (0.10 × Formatting)
```

---

## Database & Optimizations

In development environments, the application uses SQLite. To support high-throughput concurrency, avoid locking errors (`database is locked`), and run E2E test suites cleanly, the engine uses custom connection event hooks to set the following parameters:

```python
@event.listens_for(_engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA journal_mode=WAL")       # Write-Ahead Logging
        cursor.execute("PRAGMA synchronous=NORMAL")     # Faster commits safely checkpointed
        cursor.execute("PRAGMA foreign_keys=ON")        # Enforce relational integrity
    finally:
        cursor.close()
```

> [!TIP]
> **WAL Mode** allows readers to proceed concurrently without waiting for writers, greatly improving local testing speed and UI responsiveness.

---

## Payment Gateway & Subscription Flow

The premium subscription upgrade (₹9 / `900` paisa INR) is verified through Razorpay and tracked in both `payments` and `subscriptions`:
1. `POST /api/v1/payment/create-order` creates a Razorpay order via `razorpay.Client` and persists a `pending` `Payment` row.
2. `POST /api/v1/payment/verify` invokes `PaymentService.verify_and_upgrade_subscription()`, checking the HMAC-SHA256 signature (`hmac.compare_digest`), verifying `amount == 900.0`, ensuring idempotency, and atomically promoting both `User.subscription_plan` and `Subscription.plan` to `"pro"`.
3. When `is_dev=True` is passed explicitly in unit/dev test harnesses for `order_mock_` orders, signature verification can be bypassed cleanly without modifying production route checks.

---

## Testing & Verification

### Automated Unit & API Test Suite (`pytest`)
All deterministic services, security validators, settings, and FastAPI endpoints are covered under `tests/`:
```bash
.venv\Scripts\activate        # Windows
pytest tests/ -v
```
- `tests/test_security_and_config.py` — input sanitization, prompt injection patterns, settings validators, weight invariants, and keyword embedding fallback
- `tests/test_core_engines.py` — domain detection, rejection scoring determinism, hiring pipeline compounding, career simulation immutability, market radar, and blueprint fallbacks
- `tests/test_api_routes.py` — FastAPI endpoint integration tests using an isolated temporary SQLite DB

### Live E2E Verification Script (`scratch/test_all_modules.py`)
To exercise a running local server (`http://localhost:8000`) end-to-end:
```bash
python scratch/test_all_modules.py
```

---

## Project Structure

```
reBorn_i/
├── alembic/
│   ├── env.py                      # Async Alembic migration environment
│   ├── script.py.mako              # Migration template
│   └── versions/                   # Initial schema migration (9 tables)
├── app/
│   ├── __init__.py                 # Package init, __version__
│   ├── main.py                     # FastAPI app factory, CORS, exception mapping
│   ├── api/
│   │   ├── auth.py                 # JWT auth, Google OAuth, password hashing
│   │   └── routes.py               # 11 APIRouters & subscription/tracker endpoints
│   ├── config/
│   │   ├── settings.py             # Pydantic BaseSettings (env configs & validators)
│   │   ├── scoring_weights.py      # Frozen dataclass scoring configs
│   │   └── prompt_templates.py     # Version-controlled LLM templates (v1.0.0)
│   ├── models/
│   │   └── database.py             # 9 SQLAlchemy ORM models + compat synonyms
│   ├── schemas/
│   │   └── schemas.py              # Pydantic validation request/response schemas
│   ├── services/
│   │   ├── resume_processor.py     # Module A — PDF parsing & skill extraction
│   │   ├── rejection_engine.py     # Module B — 5-layer domain-aware scoring
│   │   ├── market_radar.py         # Module C — Market demand analytics
│   │   ├── career_simulation.py    # Module D — Immutable what-if simulator
│   │   ├── blueprint_generator.py  # Module E — 30/90-day plan generation
│   │   ├── hiring_pipeline.py      # Module F — Multiplicative survival math
│   │   └── payment.py              # Module G — Razorpay verification & upgrade
│   └── utils/
│       ├── database.py             # Async SQLAlchemy engine & SQLite WAL hooks
│       ├── embeddings.py           # OpenAI embeddings & TF-IDF keyword fallback
│       ├── exceptions.py           # Typed ReBornBaseError hierarchy (14 classes)
│       ├── llm_client.py           # Async OpenAI client with tenacity retries
│       ├── logging.py              # Structlog config with PII redaction
│       └── security.py             # Injection detection & PDF upload validation
├── data/
│   └── job_market_dataset.json     # Curated 20-role job market dataset
├── docs/
│   ├── ARCHITECTURE.md             # 3-tier architecture, flows, error mapping
│   ├── API_REFERENCE.md            # Complete endpoint reference
│   ├── BACKEND_MODULES.md          # Service formulas, weights & utilities
│   ├── DATABASE_SCHEMA.md          # ORM models, ER diagram & migrations
│   ├── DEPLOYMENT_AND_SECURITY.md  # Render, Vercel, OAuth & security controls
│   ├── FRONTEND_GUIDE.md           # React pages, state & routing guide
│   └── screenshots/                # UI preview screenshots
├── frontend/
│   ├── src/
│   │   ├── App.tsx                 # Public & SubscriptionGuard-protected routes
│   │   ├── api/client.ts           # Typed Axios client with JWT interceptors
│   │   ├── components/             # Layout, Sidebar, GoogleSignInButton, ScoreGauge, etc.
│   │   ├── context/                # AuthContext & SubscriptionContext
│   │   ├── modules/subscription/   # Zustand store, PaywallOverlay, PricingPage, guards
│   │   ├── pages/                  # Landing, Auth, Dashboard, Analytics & Legal pages
│   │   └── types/index.ts          # TypeScript API models
│   ├── index.html                  # Vite entry & Google GSI script
│   ├── package.json                # Frontend dependencies
│   ├── tailwind.config.js          # Warm Storybook Tailwind theme
│   ├── vercel.json                 # Vercel API rewrite & SPA fallback
│   └── vite.config.ts              # Vite proxy & manual chunk splitting
├── tests/                          # Automated pytest unit & API integration tests
├── scratch/                        # Local diagnostics & E2E verification scripts
├── alembic.ini                     # Alembic CLI configuration
├── main.py                         # Uvicorn root entry point for Render
├── pyproject.toml                  # Project metadata & pytest configuration
├── render.yaml                     # Render web service & PostgreSQL blueprint
├── requirements.txt                # Production Python dependencies
├── runtime.txt                     # Python 3.10.12 runtime pin
├── seed_test_users.py              # Local test user & subscription seeder
├── .env.example                    # Backend environment variable template
└── .env.render                     # Render environment reference template
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI API key (optional — system automatically downgrades to local fallbacks)
- Google OAuth Client ID (optional — for Google Authentication buttons)

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/Sharique002/reBorn_i.git
cd reBorn_i

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows

# Install backend dependencies
pip install -r requirements.txt

# Configure environment keys
cp .env.example .env
# Edit .env variables

# Run the local uvicorn development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will run at `http://localhost:8000`. Interactive OpenAPI specs available at `http://localhost:8000/docs`.

### Frontend Setup

```bash
# Open a new terminal and navigate to frontend
cd frontend

# Install client-side libraries
npm install

# Copy local environment files
cp .env.example .env

# Launch the Vite dev server
npm run dev
```

The frontend will run at `http://localhost:5173`.

---

## Environment Variables

| Variable | Default | Scope | Description |
|---|---|---|---|
| `ENVIRONMENT` | `development` | Backend | App context (`development` / `staging` / `production`) |
| `DATABASE_URL` | `sqlite+aiosqlite:///./reborn_dev.db` | Backend | Database URL (SQLite locally, PostgreSQL in production) |
| `JWT_SECRET_KEY` | — | Backend | Secret phrase for signing JWT tokens |
| `GOOGLE_CLIENT_ID` | — | Backend | Google OAuth Client ID for server-side verification |
| `VITE_GOOGLE_CLIENT_ID` | — | Frontend | Google OAuth Client ID for rendering sign-in button |
| `FRONTEND_URL` | `http://localhost:5173` | Backend | CORS-allowed origin address of client UI |
| `VITE_API_URL` | — | Frontend | Production backend URL (empty/relative in development) |
| `OPENAI_API_KEY` | — | Backend | Optional OpenAI developer key |
| `RAZORPAY_KEY_ID` | — | Backend | Razorpay payment merchant key identifier |
| `RAZORPAY_KEY_SECRET` | — | Backend | Razorpay verification credential signature |
| `VITE_RAZORPAY_KEY` | — | Frontend | Razorpay checkout key ID |

---

## Google OAuth Setup

Google Sign-In is configured using **Google Identity Services (GSI)** and server-side token verification with `google-auth`.

### Step-by-Step Configuration

1. **Access Google Cloud Console**:
   - Open the [Google Cloud Console Credentials Page](https://console.cloud.google.com/apis/credentials).
   - Select the project: `reborni-514720`.

2. **Publish OAuth Consent Screen (Audience)**:
   - Navigate to **Google Auth Platform > Audience** (or *OAuth consent screen*).
   - Ensure **Publishing status** is set to **In production** and **User type** is set to **External**.
   - *(When in "Testing" mode, OAuth access is restricted only to explicitly listed test users. "In production" allows any public Google user to sign in and register).*

3. **Configure OAuth 2.0 Client ID**:
   - Under **OAuth 2.0 Client IDs**, select your Web application client ID and click the **Pencil icon** to edit.
   - Under **Authorized JavaScript origins**, add:
     - `https://re-born-i.vercel.app` (production frontend)
     - `http://localhost:5173` (local Vite frontend)
     - `http://localhost:5174` (fallback local frontend)
     - `http://localhost:8000` (local backend origin)
   - Under **Authorized redirect URIs**, add:
     - `https://re-born-i.vercel.app`
     - `http://localhost:5173`

4. **Save and Propagate**:
   - Click **Save** at the bottom of the credentials page.
   - **Crucial**: Google's servers take about 5–10 minutes to propagate credentials globally. After updating, perform a hard refresh (`Ctrl + F5` or `Cmd + Shift + R`) on the web app before testing.

5. **Production Deployment Variables**:
   - Ensure environment variables are set in your deployment dashboards:
     - On **Vercel** (Frontend): `VITE_GOOGLE_CLIENT_ID = <your_google_client_id>`
     - On **Render** (Backend): `GOOGLE_CLIENT_ID = <your_google_client_id>` and `GOOGLE_CLIENT_SECRET = <your_google_client_secret>`

---

## API Documentation

All API endpoints are versioned under `/api/v1` (plus root probes `/` and `/health`). Detailed Swagger documentation is served at `/docs` outside production, and the full schema specification is documented in [docs/API_REFERENCE.md](docs/API_REFERENCE.md).

### Authentication & Health
- `GET /`, `GET /health`, `GET /api/v1/health` — System connectivity & database health probes
- `POST /api/v1/auth/register` — Sign up new account and initialize free subscription
- `POST /api/v1/auth/login` — Sign in and retrieve JWT bearer token
- `POST /api/v1/auth/google` — Sign in / sign up via Google Identity Services ID token
- `GET /api/v1/auth/me` — Read authenticated user profile

### Resumes, Analytics & Planning
- `POST /api/v1/resume/upload`, `GET /api/v1/resume/list`, `GET /api/v1/resume/{resume_id}`, `DELETE /api/v1/resume/{resume_id}`
- `POST /api/v1/analysis/rejection-risk`, `GET /api/v1/analysis/list`
- `GET /api/v1/market/radar`, `POST /api/v1/market/radar/refresh`
- `POST /api/v1/simulation/simulate`
- `POST /api/v1/blueprint/generate`, `GET /api/v1/blueprint/{blueprint_id}`
- `POST /api/v1/hiring-pipeline/simulate`
- `POST /api/v1/applications`, `GET /api/v1/applications`, `PUT /api/v1/applications/{application_id}`, `DELETE /api/v1/applications/{application_id}`

### Subscription & Payments
- `POST /api/v1/payment/create-order` — Create Razorpay payment order (₹9 / 900 paise)
- `POST /api/v1/payment/verify` — Verify Razorpay HMAC signature and upgrade to `pro`
- `GET /api/v1/subscription/status` — Authoritative database subscription plan & usage count

---

## Frontend Pages

The React SPA (`frontend/`) provides public onboarding/legal pages and 14 protected workspace views (see [docs/FRONTEND_GUIDE.md](docs/FRONTEND_GUIDE.md) for complete route and component details):

- **Public Routes:** `/` (`LandingPage`), `/login` (`Login`), `/register` (`Register`), `/privacy` (`PrivacyPolicy`), `/term` & `/terms` (`TermsOfService`)
- **Core & Profile:** `/dashboard` (`Dashboard`), `/profile` (`UserProfile`), `/pricing` (`PricingPage`), `/resume` (`ResumeUpload`)
- **Analytics & Growth:** `/pipeline` (`HiringPipeline`), `/analysis` (`RejectionAnalysis`), `/simulation` (`CareerSimulation`), `/pivot` (`CareerPivot`), `/interview` (`InterviewReadiness`), `/tracker` (`ResumeTracker`), `/market` (`MarketRadar`)
- **Planning:** `/applications` (`ApplicationTracker`), `/action-plan` (`ActionPlan`), `/blueprint` (`Blueprint`)

---

## Deployment

### Production Stack
```
User → Vercel (React Frontend) → Render (FastAPI Backend) → Managed PostgreSQL
```

### Backend — Render Hosting
1. Create a **Web Service** pointing to the repository on Render.
2. Select **Python** runtime. Build Command: `pip install --no-cache-dir -r requirements.txt`.
3. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`.
4. Configure database connection to PostgreSQL instance using `postgresql+asyncpg://...`.
5. Set `ENVIRONMENT=production`.

### Frontend — Vercel Hosting
1. Link your github repository to Vercel.
2. Select `frontend/` as the root project directory.
3. Configure `VITE_API_URL` to point to the backend server.
4. Deploy under Vite defaults.

---

## Security Guidelines

- **Prompt Injection Scanners:** Inputs pass through 12 regex filters blocking SQL injections and LLM overrides.
- **Null-Byte Sanitization:** Prevents buffer overflow attacks.
- **Structured PII Filters:** Personal details (passwords, JWT strings, social details) are filtered out of structured logs.
- **HMAC Signatures:** Direct webhook calls verify payloads before promoting plan statuses.

---

## Design Principles

- **Determinism First:** All algorithms run mathematically. No AI/LLM influences numerical scores.
- **Graceful Failures:** If OpenAI APIs return exceptions, matching keywords and offline datasets ensure normal scoring flow runs unaffected.
- **Immutable Actions:** All what-if modifications operate on deep copies. Original data remains pristine.

---

## License

Private / Internal use.

---

<p align="center">
  <sub>Built with ❤️ by <a href="https://github.com/Sharique002">Sharique Hussain</a></sub>
</p>
