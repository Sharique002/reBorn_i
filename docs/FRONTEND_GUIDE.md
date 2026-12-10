# reBorn_i — Frontend Architecture & UI Guide

The frontend (`frontend/`) is a **React 18 + TypeScript + Vite** single-page application styled with a **Warm Storybook** Tailwind theme (`#FFF8F0` cream canvas, `#2D2A32` bark text, `#F5A623` warm accent, `Nunito`, `Quicksand`, and `JetBrains Mono` typography).

---

## 1. Routing & Page Inventory (`frontend/src/App.tsx`)

### Public Routes
| Path | Component | Purpose |
|---|---|---|
| `/` | `LandingPage.tsx` | Marketing hero, 6 core feature cards, 5-step journey, stats, legal footer |
| `/login` | `Login.tsx` | Email/password login + Google Identity Services (`GoogleSignInButton`) |
| `/register` | `Register.tsx` | Account registration + Google OAuth sign-up |
| `/privacy` | `PrivacyPolicy.tsx` | Public Privacy Policy with Google API Limited Use disclosure |
| `/term`, `/terms` | `TermsOfService.tsx` | Public Terms of Service and advisory analytics disclaimer |

### Protected Routes (Wrapped in `ProtectedRoute` + `Layout`)
| Path | Page | Feature Gate (`SubscriptionGuard`) | Description |
|---|---|---|---|
| `/dashboard` | `Dashboard.tsx` | Free + Pro previews | System health indicator, workflow steps, module cards, conversion card |
| `/profile` | `UserProfile.tsx` | Free | User metadata, auth provider badge, resume history, recent analyses |
| `/pricing` | `PricingPage.tsx` | Free | Plan comparison and Razorpay Pro upgrade checkout |
| `/resume` | `ResumeUpload.tsx` | `resume_upload` (overlay check) | Drag-and-drop PDF upload, structured resume preview |
| `/pipeline` | `HiringPipeline.tsx` | `pipeline_basic` (Free) | Stage-wise survival simulation & bottleneck detection |
| `/analysis` | `RejectionAnalysis.tsx` | `diagnosis` (Pro) | 5-layer domain-aware rejection scoring & explanation |
| `/simulation` | `CareerSimulation.tsx` | `simulation` (Pro) | Interactive skill add/remove what-if impact analysis |
| `/blueprint` | `Blueprint.tsx` | `action_plan` (Pro) | 30-day and 90-day AI reinvention roadmaps |
| `/market` | `MarketRadar.tsx` | Free | Real-time skill demand rankings and future-proof score |
| `/pivot` | `CareerPivot.tsx` | `career_pivot` (Pro) | Adjacent role discovery and skill gap bridges |
| `/interview` | `InterviewReadiness.tsx` | Free | Interview preparation score & radar analytics |
| `/tracker` | `ResumeTracker.tsx` | `resume_tracking` (Pro) | Resume version score progression charts |
| `/applications` | `ApplicationTracker.tsx` | `resume_tracking` (Pro) | Kanban/list job application & rejection stage tracker |
| `/action-plan` | `ActionPlan.tsx` | `action_plan` (Pro) | Interactive 30-day task checklist roadmap |

---

## 2. State Management & Contexts

- **`AuthContext` (`frontend/src/context/AuthContext.tsx`)**:
  - Stores JWT in `localStorage.getItem('token')`, manages `user`, `token`, `loading`, `login()`, `register()`, `googleLogin()`, `refreshUser()`, and `logout()`.
- **`SubscriptionProvider` (`frontend/src/modules/subscription/SubscriptionProvider.tsx`)**:
  - Syncs authenticated `User` state into Zustand `useSubscriptionStore` and invokes `fetchStatus()` (`/api/v1/subscription/status`).
- **`useSubscriptionStore` (`frontend/src/modules/subscription/store.ts`)**:
  - Tracks `plan` (`'free' | 'pro'`), `usageCount`, `hasAccess`, `status` (`idle | loading | redirecting | confirming | success | error`), `startUpgrade()`, Razorpay checkout script loader (`https://checkout.razorpay.com/v1/checkout.js`), and `getFeatureGate()` / `canAccess()`.
- **Feature Access Map (`frontend/src/modules/subscription/access.ts`)**:
  - `FREE_FEATURES` includes `pipeline_basic`; Pro unlocks `pipeline_breakdown`, `diagnosis`, `skill_gaps`, `simulation`, `action_plan`, `career_pivot`, `resume_tracking`, and `resume_upload`.

---

## 3. API Client (`frontend/src/api/client.ts`)

- **Base URL Resolution (`getApiBase`)**:
  1. Uses `import.meta.env.VITE_API_URL` + `/api/v1` if configured.
  2. Falls back to `https://reborn-i-bxz3.onrender.com/api/v1` on non-localhost production origins.
  3. Uses relative `/api/v1` locally (proxied by Vite to `http://localhost:8000`).
- **Interceptors**:
  - Attaches `Authorization: Bearer <token>` on every outgoing request.
  - Handles `401` responses by clearing `token` and redirecting to `/login` outside public routes (`/`, `/login`, `/register`).
- **Typed Namespaces:** `authAPI`, `resumeAPI`, `analysisAPI`, `marketAPI`, `simulationAPI`, `blueprintAPI`, `healthAPI`, `hiringPipelineAPI`, `profileAPI`, `paymentAPI`, `subscriptionAPI`.

---

## 4. Build, Chunking & Vercel Routing

- **`frontend/vite.config.ts`**:
  - Splits vendor chunks for optimal caching: `vendor-react`, `vendor-motion`, `vendor-charts`, and `vendor-icons`.
  - Proxies `/api` requests to `http://localhost:8000` during `npm run dev`.
- **`frontend/vercel.json`**:
  - Rewrites `/api/v1/:path*` to `https://reborn-i-bxz3.onrender.com/api/v1/:path*` and falls back all SPA routes (`/(.*)`) to `/index.html`.
- **Visual Assets (`docs/screenshots/`)**:
  - `docs/screenshots/landing_page.png`
  - `docs/screenshots/login_page.png`
