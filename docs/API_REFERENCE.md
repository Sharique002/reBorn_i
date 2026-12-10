# reBorn_i — REST API Reference

Base API Prefix: `/api/v1` (Interactive OpenAPI docs available at `/docs` and `/redoc` when `ENVIRONMENT != "production"`).

Authentication uses HTTP Bearer JWT tokens (`Authorization: Bearer <access_token>`).

---

## 1. Root & System Health

| Method | Path | Auth | Status | Response |
|---|---|---|---|---|
| `GET` | `/` | Public | `200` | `{"status": "running", "app": "reBorn_i", "version": "1.0.0"}` |
| `GET` | `/health` | Public | `200` | `{"status": "ok"}` |
| `GET` | `/api/v1/health` | Public | `200` | `HealthResponse` (`status`, `version`, `environment`, `database`, `timestamp`) |

---

## 2. Authentication (`/api/v1/auth`)

### `POST /api/v1/auth/register`
Register a new local account and initialize a free `Subscription`.
- **Auth:** Public
- **Request (`UserCreate`):** `email` (EmailStr), `password` (8–128 chars), `full_name` (optional, max 255)
- **Response (`201`):** `UserResponse` (`id`, `email`, `full_name`, `is_active`, `auth_provider`, `avatar_url`, `subscription_plan`, `subscription_started_at`, `created_at`)
- **Errors:** `409 Conflict` if email already exists.

### `POST /api/v1/auth/login`
Authenticate local user credentials and issue a JWT token (`HS256`, default 60 minutes TTL).
- **Auth:** Public
- **Request (`UserLogin`):** `email`, `password`
- **Response (`200`):** `TokenResponse` (`access_token`, `token_type: "bearer"`, `expires_in`)
- **Errors:** `401 Unauthorized` on invalid credentials or deactivated account.

### `GET /api/v1/auth/me`
Fetch the authenticated user's profile.
- **Auth:** Bearer JWT
- **Response (`200`):** `UserResponse`

### `POST /api/v1/auth/google`
Verify a Google Identity Services ID token against allowed client IDs (`GOOGLE_CLIENT_ID`), automatically create/link the user account + free subscription, and issue a JWT token.
- **Auth:** Public
- **Request (`GoogleLoginRequest`):** `id_token`
- **Response (`200`):** `TokenResponse`
- **Errors:** `401 Unauthorized` on invalid, expired, or audience-mismatched token.

---

## 3. Resume Processing (`/api/v1/resume`)

### `POST /api/v1/resume/upload`
Upload a PDF resume (`multipart/form-data`, field name `file`), validate PDF signature and size, extract structured resume JSON, and persist.
- **Auth:** Bearer JWT
- **Response (`201`):** `ResumeUploadResponse` (`id`, `filename`, `status`, `structured_data`, `skills_count`, `created_at`)
- **Errors:** `400` (`FileValidationError`), `422` (`CorruptedFileError`, `PDFExtractionError`, `ResumeProcessingError`).

### `GET /api/v1/resume/list`
List all resumes owned by the authenticated user (most recent first).
- **Auth:** Bearer JWT
- **Response (`200`):** `list[dict]` with `id`, `filename`, `skills_count`, `experience_level`, `created_at`.

### `GET /api/v1/resume/{resume_id}`
Retrieve full structured data for a specific user-owned resume (`UUID`).
- **Auth:** Bearer JWT
- **Response (`200`):** `ResumeUploadResponse`
- **Errors:** `404 Not Found`.

### `DELETE /api/v1/resume/{resume_id}`
Delete a user-owned resume and cascade-delete associated analyses/simulations.
- **Auth:** Bearer JWT
- **Response (`204`):** No Content
- **Errors:** `404 Not Found`.

---

## 4. Rejection Analysis (`/api/v1/analysis`)

### `GET /api/v1/analysis/list`
Return up to 5 most recent rejection analyses for the authenticated user.
- **Auth:** Bearer JWT
- **Response (`200`):** `list[dict]` with `id`, `job_title`, `risk_score`, `risk_level`, `created_at`.

### `POST /api/v1/analysis/rejection-risk`
Run the deterministic 5-layer domain-aware rejection engine and generate an optional post-scoring LLM explanation.
- **Auth:** Bearer JWT
- **Request (`RejectionAnalysisRequest`):** `resume_id` (UUID), `job_description` (50–10000 chars), `job_title` (optional), `required_skills` (optional `list[str]`)
- **Response (`200`):** `RejectionAnalysisResponse` (`final_risk_percent`, `risk_score`, `risk_level`, `risk_breakdown`, `highest_risk_area`, `secondary_risk_area`, `why_risk_is_high`, `recommended_actions`, `behavior_guidance_message`, `confidence_interval`, `component_scores`, `top_rejection_reasons`, `skill_gaps`, `domain_detected`, `model_used`, `explanation`, `created_at`)
- **Errors:** `400` (`PromptInjectionError` or unprocessed resume), `404` (resume not found).

---

## 5. Market Radar (`/api/v1/market`)

### `GET /api/v1/market/radar`
Compute or return cached market skill demand rankings (`top_skills`, `total_jobs_analyzed`, `snapshot_date`) and optional personalized future-proof scores when `?resume_id=<uuid>` is supplied.
- **Auth:** Bearer JWT
- **Response (`200`):** `MarketRadarResponse` (`top_skills`, `total_jobs_analyzed`, `snapshot_date`, `user_future_proof_score`, `user_aligned_skills`, `user_missing_high_demand`).

### `POST /api/v1/market/radar/refresh`
Queue an asynchronous FastAPI background task to force-refresh the market radar cache.
- **Auth:** Bearer JWT
- **Response (`200`):** `{"status": "refresh_queued", "message": "Market data refresh has been queued."}`

---

## 6. Career Simulation (`/api/v1/simulation`)

### `POST /api/v1/simulation/simulate`
Simulate adding and/or removing skills on a copy of the user's resume without mutating persisted resume records.
- **Auth:** Bearer JWT
- **Request (`CareerSimulationRequest`):** `resume_id` (UUID), `job_description` (50–10000 chars), `skills_to_add` (`list[str]`), `skills_to_remove` (`list[str]`)
- **Response (`200`):** `CareerSimulationResponse` (`id`, `before_metrics`, `after_metrics`, `risk_delta`, `skills_added`, `skills_removed`, `explanation`, `created_at`)
- **Errors:** `400` (`PromptInjectionError`, `SimulationError`, or unprocessed resume), `404` (resume not found).

---

## 7. Reinvention Blueprint (`/api/v1/blueprint`)

### `POST /api/v1/blueprint/generate`
Generate and store a structured 30-day (`30_day`) or 90-day (`90_day`) action blueprint with automatic template fallback if OpenAI is unavailable.
- **Auth:** Bearer JWT
- **Request (`BlueprintRequest`):** `resume_id` (UUID), `job_description` (50–10000 chars), `target_role` (2–255 chars), `plan_type` (`"30_day"` or `"90_day"`)
- **Response (`201`):** `BlueprintResponse`

### `GET /api/v1/blueprint/{blueprint_id}`
Retrieve a previously generated blueprint owned by the authenticated user.
- **Auth:** Bearer JWT
- **Response (`200`):** `BlueprintResponse`
- **Errors:** `404 Not Found`.

---

## 8. Hiring Pipeline Simulator (`/api/v1/hiring-pipeline`)

### `POST /api/v1/hiring-pipeline/simulate`
Compute deterministic multiplicative stage-wise survival probabilities, bottlenecks, improvements, and confidence intervals.
- **Auth:** Public (stateless deterministic computation)
- **Request (`HiringPipelineRequest`):** `ATS_risk`, `Recruiter_risk`, `Market_risk`, `Grammar_risk`, `Formatting_risk` (`0.0–1.0`), `domain` (`"TECH"` or `"NON_TECH"`)
- **Response (`200`):** `HiringPipelineResponse` (`domain_detected`, `pipeline_survival`, `pipeline_survival_percent`, `primary_bottleneck_stage`, `secondary_bottleneck_stage`, `why_this_stage_is_weak`, `improvement_actions`, `behavior_guidance_message`, `confidence_interval`, `confidence_interval_percent`, `chart_base64`)
- **Errors:** `400` (`HiringPipelineError`).

---

## 9. Payments & Subscriptions (`/api/v1/payment` & `/api/v1/subscription`)

### `POST /api/v1/payment/create-order`
Create a ₹9 (`900` paisa INR) Razorpay order and persist a `pending` `Payment` row.
- **Auth:** Bearer JWT
- **Request (`PaymentCreateRequest`):** `{}`
- **Response (`201`):** `PaymentResponse` (`order_id`, `amount: 9.0`, `currency: "INR"`, `status`, `created_at`)

### `POST /api/v1/payment/verify`
Verify Razorpay HMAC-SHA256 signature and atomically promote the user to `"pro"`.
- **Auth:** Bearer JWT
- **Request (`PaymentVerifyRequest`):** `razorpay_order_id`, `razorpay_payment_id`, `razorpay_signature`
- **Response (`200`):** `PaymentVerifyResponse` (`success: true`, `message`, `subscription_plan: "pro"`)
- **Errors:** `400` (`PaymentError`), `404` (payment record not found).

### `GET /api/v1/subscription/status`
Return the user's authoritative database subscription status and analysis usage count.
- **Auth:** Bearer JWT
- **Response (`200`):** `SubscriptionStatusResponse` (`plan`, `usageCount`, `hasAccess`, `featureAccess`)

---

## 10. Application Tracker (`/api/v1/applications`)

### `POST /api/v1/applications`
Create a tracked job application record.
- **Auth:** Bearer JWT
- **Request (`ApplicationTrackerCreate`):** `company_name`, `role`, `status` (default `"applied"`), `rejection_stage` (optional)
- **Response (`201`):** `ApplicationTrackerResponse`

### `GET /api/v1/applications`
List all tracked applications for the authenticated user ordered by `applied_at` descending.
- **Auth:** Bearer JWT
- **Response (`200`):** `list[ApplicationTrackerResponse]`

### `PUT /api/v1/applications/{application_id}`
Update fields (`company_name`, `role`, `status`, `rejection_stage`) on a tracked application.
- **Auth:** Bearer JWT
- **Request (`ApplicationTrackerUpdate`):** partial update fields
- **Response (`200`):** `ApplicationTrackerResponse`
- **Errors:** `404 Not Found`.

### `DELETE /api/v1/applications/{application_id}`
Delete a tracked job application.
- **Auth:** Bearer JWT
- **Response (`204`):** No Content
- **Errors:** `404 Not Found`.
