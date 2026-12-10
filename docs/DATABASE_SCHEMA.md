# reBorn_i — Database Schema & Migration Architecture

reBorn_i uses **SQLAlchemy 2.0 (async)** with `Mapped` annotations and string-based UUID primary keys (`String(36)`) for full portability between **SQLite (`aiosqlite`)** in development and **PostgreSQL (`asyncpg`)** in production.

---

## 1. Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o| subscriptions : "has one"
    users ||--o{ resumes : "uploads"
    users ||--o{ analysis_reports : "owns"
    users ||--o{ blueprints : "generates"
    users ||--o{ career_simulations : "runs"
    users ||--o{ payments : "initiates"
    users ||--o{ application_tracker : "tracks"
    resumes ||--o{ analysis_reports : "evaluated in"
    resumes ||--o{ career_simulations : "simulated from"
```

---

## 2. Table & Model Reference (`app/models/database.py`)

### 1. `users` (`User`)
- **Primary Key:** `id` (`String(36)` UUID)
- **Columns:** `email` (unique, indexed), `password_hash` (nullable for OAuth users), `full_name`, `auth_provider` (`"local"` | `"google"`), `google_id` (unique, nullable), `avatar_url`, `is_active` (bool), `role` (indexed, default `"user"`), `subscription_plan` (`"free"` | `"pro"`), `subscription_started_at`, `created_at`, `updated_at`.
- **Backward-Compatibility Synonym:** `hashed_password = synonym("password_hash")`.
- **Cascades:** `cascade="all, delete-orphan"` across `resumes`, `analyses`, `blueprints`, `payments`, `subscription`, and `applications`.

### 2. `subscriptions` (`Subscription`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Key:** `user_id` -> `users.id` (`ON DELETE CASCADE`, unique, indexed)
- **Columns:** `plan` (`"free"` | `"pro"`), `status` (`"active"` | `"cancelled"` | `"expired"`), `payment_status` (`"pending"` | `"completed"` | `"failed"`), `expires_at`, `created_at`.

### 3. `resumes` (`Resume`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Key:** `user_id` -> `users.id` (`ON DELETE CASCADE`)
- **Columns:** `file_url`, `extracted_text`, `resume_score`, `domain_type`, `structured_data` (JSON), `skills` (JSON), `experience_years`, `experience_level`, `embedding_vector` (JSON), `status` (`"pending"` | `"processed"` | `"failed"`), `error_message`, `created_at`, `updated_at`.
- **Backward-Compatibility Synonyms:** `filename = synonym("file_url")`, `raw_text = synonym("extracted_text")`.

### 4. `analysis_reports` (`RejectionAnalysis`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Keys:** `user_id` -> `users.id` (`ON DELETE CASCADE`), `resume_id` -> `resumes.id` (`ON DELETE CASCADE`)
- **Columns:** `ats_score`, `recruiter_score`, `market_score`, `grammar_score`, `formatting_score`, `interview_probability`, `report_json` (JSON), `job_description`, `job_title`, `risk_score`, `top_rejection_reasons` (JSON), `skill_gaps` (JSON), `component_scores` (JSON), `explanation` (JSON), `created_at`.

### 5. `market_snapshots` (`MarketSnapshot`)
- **Primary Key:** `id` (`String(36)`)
- **Columns:** `skill_frequency` (JSON), `demand_index` (JSON), `top_skills` (JSON), `total_jobs_analyzed` (Integer), `snapshot_date`, `created_at`.

### 6. `blueprints` (`Blueprint`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Key:** `user_id` -> `users.id` (`ON DELETE CASCADE`)
- **Columns:** `plan_type` (`"30_day"` | `"90_day"`), `target_role`, `plan_data` (JSON), `risk_score_at_creation`, `skill_gaps_at_creation` (JSON), `prompt_template_version`, `created_at`.

### 7. `career_simulations` (`CareerSimulation`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Keys:** `user_id` -> `users.id` (`ON DELETE CASCADE`), `resume_id` -> `resumes.id` (`ON DELETE CASCADE`)
- **Columns:** `job_description`, `original_skills` (JSON), `modified_skills` (JSON), `skills_added` (JSON), `skills_removed` (JSON), `before_metrics` (JSON), `after_metrics` (JSON), `risk_delta`, `created_at`.

### 8. `payments` (`Payment`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Key:** `user_id` -> `users.id` (`ON DELETE CASCADE`, indexed)
- **Columns:** `order_id` (unique, indexed), `payment_id` (indexed), `amount` (`Float`, paisa), `currency` (`"INR"`), `razorpay_signature`, `status` (`"pending"` | `"completed"` | `"failed"`), `created_at` (indexed), `updated_at`.
- **Backward-Compatibility Synonyms:** `razorpay_order_id = synonym("order_id")`, `razorpay_payment_id = synonym("payment_id")`.

### 9. `application_tracker` (`ApplicationTracker`)
- **Primary Key:** `id` (`String(36)`)
- **Foreign Key:** `user_id` -> `users.id` (`ON DELETE CASCADE`, indexed)
- **Columns:** `company_name`, `role`, `status` (default `"applied"`), `rejection_stage`, `applied_at`.

---

## 3. Engine Configuration & Optimizations (`app/utils/database.py`)

### SQLite (Development)
When `DATABASE_URL` begins with `sqlite`:
- Uses `StaticPool` with `check_same_thread=False`.
- Registers a SQLAlchemy `connect` event listener applying:
  ```sql
  PRAGMA journal_mode=WAL;
  PRAGMA synchronous=NORMAL;
  PRAGMA foreign_keys=ON;
  ```
  Enabling concurrent readers, faster writes, and enforced `ON DELETE CASCADE` integrity.

### PostgreSQL (Production)
- Uses `DB_POOL_SIZE` (default `10`), `DB_MAX_OVERFLOW` (default `20`), and `pool_pre_ping=True`.
- `Settings.validate_database_url()` automatically rewrites `postgres://` and `postgresql://` connection strings from Render into `postgresql+asyncpg://`.

---

## 4. Alembic Migrations & Dev Seeding

- **Configuration:** `alembic.ini` & `alembic/env.py` dynamically pull `settings.DATABASE_URL` and `Base.metadata`.
- **Initial Revision:** `alembic/versions/ae9a58617fca_initial_schema_migration.py` provisions all 9 tables, indexes, and foreign-key constraints.
- **Common Commands:**
  ```bash
  alembic upgrade head
  alembic revision --autogenerate -m "describe change"
  ```
- **Test User Seeding:** Run `python seed_test_users.py` to populate local test users and corresponding `Subscription` rows (`test01@example.com`, `test02@example.com`, `test03@example.com` [pro], `test04@gmail.com`, `qa@test.com`).
