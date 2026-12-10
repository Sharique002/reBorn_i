# reBorn_i — Deployment, Google OAuth & Security Operations

---

## 1. Production Hosting Topology

- **Frontend:** Vercel (`https://re-born-i.vercel.app`) — root directory `frontend/`, configured via `frontend/vercel.json`.
- **Backend:** Render (`https://reborn-i-bxz3.onrender.com`) — configured via `render.yaml`, `main.py`, `runtime.txt` (`python-3.10.12`), and `.renderignore`.
- **Database:** Render Managed PostgreSQL (`reborni-postgres`), linked to `DATABASE_URL` and automatically normalized to `postgresql+asyncpg://` by `Settings.validate_database_url()`.

### Render Blueprint (`render.yaml`)
- **Build Command:** `pip install --no-cache-dir -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment Flags:** `ENVIRONMENT=production`, `DEBUG=false`, `PYTHON_VERSION=3.10.12`
- **Exclusions (`.renderignore`):** Excludes `frontend/`, `node_modules/`, `.env`, `*.db`, `*.md`, and cache directories to keep backend deployments lightweight.

### Vercel Proxy & SPA Routing (`frontend/vercel.json`)
- Proxies `/api/v1/:path*` to `https://reborn-i-bxz3.onrender.com/api/v1/:path*`.
- Routes all client-side React Router paths (`/(.*)`) to `/index.html` (supporting `/privacy`, `/term`, `/dashboard`, etc.).

---

## 2. Environment Variables Checklist

### Backend (Render)
| Variable | Required | Notes |
|---|---|---|
| `ENVIRONMENT` | Yes | `production` (disables `/docs` and `/redoc`, enables JSON logs) |
| `DEBUG` | Yes | `false` in production |
| `DATABASE_URL` | Yes | PostgreSQL connection string (`asyncpg` auto-rewritten) |
| `JWT_SECRET_KEY` | Yes | High-entropy random secret (`min_length=16`) |
| `GOOGLE_CLIENT_ID` | Yes | Supports comma-separated allowed client IDs |
| `GOOGLE_CLIENT_SECRET` | Optional | OAuth client secret stored securely in host env only |
| `FRONTEND_URL` | Yes | `https://re-born-i.vercel.app` |
| `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` | For billing | Razorpay merchant keys |
| `OPENAI_API_KEY` | Optional | Enables LLM explanations & blueprints (fallbacks active if unset) |

### Frontend (Vercel)
| Variable | Required | Notes |
|---|---|---|
| `VITE_GOOGLE_CLIENT_ID` | Yes | Matches backend `GOOGLE_CLIENT_ID` |
| `VITE_API_URL` | Optional | Leave blank to use Vercel proxy `/api/v1` or set Render URL |
| `VITE_RAZORPAY_KEY` | For billing | Public Razorpay checkout key ID |

---

## 3. Google OAuth 2.0 Verification & Origin Rules

- **Google Identity Services (`GoogleSignInButton.tsx`)** loads `https://accounts.google.com/gsi/client` and posts the credential `id_token` to `POST /api/v1/auth/google`.
- **Backend Verification (`google_authenticate` in `app/api/auth.py`):**
  - Verifies signature, issuer, and expiry (`clock_skew_in_seconds=30`) via `google.oauth2.id_token.verify_oauth2_token()`.
  - Accepts all comma-separated `GOOGLE_CLIENT_ID` entries plus the primary active client ID so frontend/backend rollouts remain seamless.
  - Auto-links Google accounts to existing email accounts or creates a new `User` + default free `Subscription`.
- **Consent Screen Compliance:**
  - Publishing status: `In production` (`External`).
  - Public compliance pages served at `/privacy` (`PrivacyPolicy.tsx`) and `/term` / `/terms` (`TermsOfService.tsx`).
  - Authorized JavaScript origins must list `https://re-born-i.vercel.app` and `http://localhost:5173`.

---

## 4. Security Controls

1. **Password & Token Security (`app/api/auth.py`):**
   - Passwords hashed with `passlib` (`bcrypt`).
   - JWT signed with `HS256` (`python-jose`), validating `"type": "access"`, active account status, and expiration.
2. **Prompt Injection Defense (`app/utils/security.py`):**
   - `check_prompt_injection()` evaluates user inputs (`job_description`, `job_title`, `target_role`) against 12 compiled regexes (`INJECTION_PATTERNS`) and raises `PromptInjectionError` (`400 Bad Request`).
   - `sanitize_text()` strips null bytes (`\x00`), normalizes line endings, and collapses excessive whitespace.
3. **Upload Hardening (`validate_upload_file`):**
   - Enforces `ALLOWED_FILE_TYPES` (`application/pdf`), `.pdf` extension, non-empty payload, `MAX_FILE_SIZE_MB` (`10` MB), and `%PDF-` magic-byte header verification.
4. **Payment Integrity (`app/services/payment.py`):**
   - Validates expected ₹9 (`900.0` paisa) order amount and verifies Razorpay signatures using constant-time `hmac.compare_digest()`.
5. **Log Redaction & Safe 500 Responses:**
   - `sanitize_log_event()` (`app/utils/logging.py`) redacts keys in `SENSITIVE_FIELDS` (`password`, `access_token`, `token`, `secret`, `api_key`, `authorization`, `cookie`, `ssn`, `credit_card`).
   - Route handlers log stack traces internally and return generic `500` error messages to clients.
