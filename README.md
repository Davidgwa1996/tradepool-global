# TradePool Global — Trade Together. Reach Further.

**Independent TradePool concept project — not authorised, affiliated with or endorsed by any specific bank.**

TradePool Global provides a responsive, structured marketplace for Kenyan buyers, suppliers, importers, exporters and contractors to create **private business accounts**, select precise catalogue products, submit trade requests, discover approved public pools and propose new pools. Pool proposals remain **PENDING_REVIEW** until explicitly reviewed. No platform operator, supplier or customer is presented as bank-verified solely because they registered.


## Motion, layout and release-quality update (11 October 2026)

The homepage now features KGBA-inspired **behaviour** (large alternating photo/text cards and subtle scroll-linked movement), implemented with the existing Motion for React library; it is not a copy of KGBA's artwork, identity or an assertion about KGBA's unverified JavaScript stack.

- Hero product photography changes about every **5.1 seconds**, with overlapping scale and opacity transitions instead of the old slow eight-second timer.
- Five Ways to Trade now displays **two large readable photographic cards per desktop row** and one per mobile row; the final card spans both desktop columns.
- The complete six-stage trade journey is **one enlarged, automatically advancing slide** with previous/next, play/pause and direct stage-selection controls. Auto-advance stops offscreen, during hovering, when the tab is hidden and for reduced-motion users.
- Landing-page catalogue photographs display **three per desktop row**, and each selected catalogue's product cards can also display three per row on wide desktop.
- Dedicated **real-browser QA** (`scripts/browser_smoke.py`) for Chromium, Firefox and WebKit, plus safe read-only load testing, a real local API/database integration runner, a **separate-database** `pg_dump`/`pg_restore` rehearsal and a local backend-restart recovery check.

**Crucial validation limits:** source syntax, backend tests and an SQLite migration check can pass without proving the Next.js production build, 3-browser rendering, actual PostgreSQL recovery or Railway staging resilience. Follow `docs/PRODUCTION_QA_RECOVERY.md`. Don't announce regulated trade or banking production readiness from this design release.

### Apply this update to the existing Windows folder

Download `TradePool_Motion_QA_InPlace_Patch.zip` and `Install-TradePool-Motion-QA.ps1` into your Downloads folder. **Do not unzip over the live project.** Open VS Code's PowerShell terminal:

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
docker compose ps
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\Install-TradePool-Motion-QA.ps1" -ProjectPath "$env:USERPROFILE\KCB_TradePool_Investor_Complete" -PatchZip "$env:USERPROFILE\Downloads\TradePool_Motion_QA_InPlace_Patch.zip"
docker compose ps
Start-Process http://localhost:3000
```

The installer verifies SHA-256 hashes, backs up PostgreSQL and affected code, does not replace `.env` or Compose configuration, and rebuilds the frontend. Existing accounts/pools remain in the same named PostgreSQL volume. Keep the backup folder.

## Member management and operator-managed site content (October 2026 update)

The source now includes member-owned **Edit profile** (`/profile`), in-app **Notifications** (`/notifications`), confirmed **Close my account** and owner-only pending-pool cancellation/deletion and pre-execution pool closure, with applicant notifications. Business identity changes clear prior verification, and account closure invalidates every session and blocks login. An account with an unresolved approved pool or active participation must first contact support / withdraw; records are retained as documented, not immediately physically erased.

The administrator dashboard (`/admin`) now offers **Website management** to upload limited JPEG/PNG/WebP images (max 1 MiB, 64–4000 px), write and update editorial cards, save drafts and explicitly publish to the public landing page. This is not a public upload feature. An existing operator must be manually reviewed and promoted in a controlled local environment:

```powershell
# Example for a local demo ONLY after verifying your own account; replace the email safely:
# docker compose exec -T db psql -U tradepool -d tradepool_demo -c "UPDATE accounts SET role='admin' WHERE email='verified-admin@example.test' AND status='ACTIVE';"
```

Content upload is controlled by `ENABLE_ADMIN_CMS`; the included local `compose.override.yaml` enables it for evaluation. It is disabled by default for production. Images are currently stored in PostgreSQL; replace this with a managed object-storage/CDN service before high volume.

**Basic rate-limit and audit controls** are built in; production still needs WAF/edge throttling, MFA, KYB, email verification and formal audit/event-retention policies. `/health/ready` checks database reachability and includes `X-Request-ID`. Full production sign-off is documented in `docs/PRODUCTION_READINESS_AND_GATES.md`.

### Install this in the existing Windows project

Use the separate release files `TradePool_Final_Foundation_InPlace_Patch.zip` and `Install-TradePool-Final-Foundation.ps1`. Download both into `%USERPROFILE%\Downloads`, then run:

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
docker compose ps
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\Install-TradePool-Final-Foundation.ps1" -ProjectPath "$env:USERPROFILE\KCB_TradePool_Investor_Complete" -PatchZip "$env:USERPROFILE\Downloads\TradePool_Final_Foundation_InPlace_Patch.zip"
docker compose ps
Invoke-RestMethod http://localhost:8000/health/ready
Start-Process http://localhost:3000/profile
```

The installer backs up the current Postgres database and changed source files, verifies SHA-256 hashes and **never removes the named Docker volume**. `compose.yaml` is intentionally left untouched in the in-place update to preserve your original Compose project/database mapping.

## Capabilities included

- Premium landing page, mobile responsive menu, back navigation, scrolling indicator, reduced-motion support and Figma-ready design tokens.
- Original AI-generated category photographs stored in `frontend/public/images`, and an illustrated **single-player video walkthrough, captions and optional locally generated female voice-over** in `frontend/public/videos` (not live transaction footage). A Windows script optionally produces a locally voiced MP4.
- 23 structured business categories with original photographic assets and one-at-a-time Motion rotation (pause/previous/next), product selections and an Other item subject to review.
- Five plainly explained trade routes: Buy Local, Import, Export, Supply and Contract. Kenya-first international origin/destination country and gateways are stored as structured data and used in matching.
- Weekly GitHub Dependabot dependency-update proposals and existing continuous-integration build/test workflow; production code changes must be reviewed. See `docs/SAFE_AUTOMATIC_UPDATES.md`.
- Email/password account registration, sign-in, sign-out, editable personal profile, private notifications, account closure and private dashboard.
- Argon2id password hashes, random database-backed sessions, same-origin Next.js BFF, HTTP-only cookies and account ownership enforcement.
- Private database-backed trade requests, financing-preference-first form, pool creation for review, publicly browsable approved pools with application place counts, and signup/login-gated applications. Counts represent application slots, not stock or verified financing.
- Admin-only pending pool queue and operator review; visibility-only approvals are disabled unless explicitly enabled.
- Two original AI-generated illustrations of businesspeople reviewing and handling warehouse goods on the public landing page; all are concept photos, not actual clients.
- A comprehensive help centre, public pages, catalogue, suppliers and logistics operating-model pages.
- Browser TTS with device voice selection, video captions, chapter controls and transcript; optional Windows recorded-narration export.
- Defensive security headers, origin checks, anonymous pool-read restrictions, database migration for application limits, and manual/browser QA instructions.

**Not implemented:** production identity verification, company KYB, email verification, MFA, password reset, legal customer onboarding, consumer data-subject handling, bank integrations, payment initiation, loan underwriting, commercial supplier RFQs, financial holds, shipping APIs, real delivery confirmations. Do not describe this build as production-ready regulated trade execution. Run it locally or in a controlled beta environment while adding these systems.

## Stack and versions

- Node.js **24**, Next.js **16.x**, React **19.x**, TypeScript **5.8+**.
- Tailwind CSS **4.x**, Motion for React **12.x**, Lucide React.
- Python **3.12**, FastAPI **0.115+**, SQLAlchemy **2.x**, Pydantic **2.x**, Alembic **1.x**.
- PostgreSQL **16**, argon2-cffi, Uvicorn, Psycopg 3.
- Docker Desktop with Docker Compose. Git/GitHub and Railway for eventual deployment.

Exact resolved versions are determined by the Docker build and installed dependency lock data; a frozen `package-lock.json` must be generated and reviewed before a public deployment. Package constraints in manifests are listed in `frontend/package.json` and `backend/requirements.txt`.

## Local prerequisites and extraction (Windows / VS Code)

1. Install **VS Code** and **Docker Desktop** (WSL2 Linux backend). Node.js 24 and Python 3.12 are optional if Docker runs all services.
2. Extract the ZIP to `C:\Users\njaud\TradePool_Global_Platform` or your preferred workspace.
3. In VS Code, select **File → Open Folder**, choose the extracted project root containing `compose.yaml`, `frontend`, `backend` and `README.md`.
4. Open **Terminal → New Terminal** and use PowerShell.
5. Create `.env` from `.env.example` and set a **unique** strong local database password. Never commit `.env` or banking credentials.

```powershell
Set-Location "$env:USERPROFILE\TradePool_Global_Platform"
Copy-Item .env.example .env
notepad .env
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

Visit `http://localhost:3000` for the website or `http://localhost:8000/docs` for FastAPI. Backend `/health` reports bank integration as disabled.

### Updating the existing TradePool project safely

**Do not overwrite the database or rename the working project folder.** Download `TradePool_Global_InPlace_Patch.zip` and `Install-TradePool-Global.ps1`, then follow `docs/VS_CODE_GLOBAL_UPDATE.md`. The patch creates a PostgreSQL and source-code backup first, validates file hashes and rebuilds the frontend/backend. The migration is additive and keeps existing accounts and pool requests.

**Local compatibility note:** The legacy Windows workspace folder and Docker Compose project identifier are retained in the in-place update only, to preserve the existing Docker PostgreSQL volume and avoid losing customer test records. They do not identify the platform's public brand or bank affiliation. The clean new-project distribution uses `TradePool_Global_Platform` and `tradepool-global`.

## Install dependencies and run tests (PowerShell)

With Node.js 24 installed:

```powershell
Set-Location .\frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
Set-Location ..
```

With Python 3.12 installed:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
Set-Location .\backend
..\.venv\Scripts\python.exe -m pytest -q tests
Set-Location ..
.\.venv\Scripts\python.exe .\scripts\doctor.py --full
```

The `doctor.py --fix-safe` mode may format code using installed tools, but it cannot automatically fix logical bugs, vulnerabilities, database transitions or bank integration. Review any changes before applying them.

For DB verification:

```powershell
docker compose exec -T db psql -U tradepool -d tradepool_demo -c "\dt"
docker compose exec -T db psql -U tradepool -d tradepool_demo -c "SELECT reference,status FROM trade_pools ORDER BY id DESC LIMIT 10;"
```

## Directory overview

```text
TradePool_Global_Platform/
├── frontend/
│   ├── src/app/                 # App Router landing, accounts, pools, requests, guides
│   ├── src/app/api/             # Server-side session BFF and authenticated API proxy
│   ├── src/components/          # Header, Footer, responsive visuals and photographs
│   ├── public/images/           # Original AI-generated product photographs
│   ├── public/videos/           # Original animated concept walkthrough MP4
│   ├── package.json             # Frontend dependencies
│   └── Dockerfile
├── backend/
│   ├── app/models.py            # Account, session, catalogue, trade and pool models
│   ├── app/marketplace.py       # Authentication, privacy-gated CRUD and admin API
│   ├── app/main.py              # FastAPI application
│   ├── app/seed.py              # Generic catalogue seed; no false pools
│   ├── alembic/versions/        # Baseline + schema replacement migration
│   ├── tests/                   # Backend privacy, auth and workflow tests
│   └── Dockerfile
├── scripts/                    # Review, migration, local operator scripts
├── docs/                       # Railway, design, security and validation notes
├── design/                     # Figma handoff guidance and design tokens
├── .github/workflows/          # Backend, migration and frontend CI checks
├── compose.yaml
├── .env.example
└── README.md
```

## Architectural decisions and trade-offs

- **Monorepo / modular backend:** One codebase with separate frontend, backend and DB services enables independent deployment and testability without premature microservices.
- **BFF / session security:** The frontend's same-origin API facade owns the HTTP-only session cookie; raw session tokens are not returned to frontend JavaScript. Backend routes verify the account against a hashed session token stored in SQL.
- **Argon2id hashing:** Password hashes use argon2-cffi. Sessions expire after seven days. A mature rollout also needs login throttling, MFA, recovery, email verification, session management UX and security assessment.
- **Privacy:** Trades/pool proposals are owner-scoped; a creator's identity is omitted from approved public pool views. There are no member-to-member messages.
- **Review gates:** New accounts are UNVERIFIED and new pool proposals are PENDING_REVIEW. Open publication requires both admin permissions and an explicit environment gate. Actual banking and product compliance decisions are out of scope.
- **Catalogue:** Deterministic choice sets avoid LLM-invented product classifications; Other is blocked until adequate description and review.
- **Custom imagery:** Original generated product scenes are provided locally as WebP, so the public catalogue does not depend on an external image host. Design tokens may be imported into Figma; no proprietary `.fig` source is promised.

## Environment variables

| Variable | Usage |
|---|---|
| `LOCAL_DB_PASSWORD` | Local PostgreSQL password used by Docker Compose |
| `DATABASE_URL` | Server-only database connection string (Railway backend) |
| `API_BASE_URL` | Server-only FastAPI URL used by Next.js BFF |
| `CORS_ORIGINS` | Explicit allowed origins for backend API |
| `ALLOW_BETA_SIGNUPS` | Backend default `false`; Compose sets `true` for local demo testing |
| `ALLOW_POOL_PUBLICATION` | Backend default `false`; keep disabled without operational eligibility and legal verification |
| `TP_COOKIE_SECURE` | Set `true` for HTTPS production deployments; Compose sets `false` on local HTTP |

Never use `NEXT_PUBLIC_` for secrets. `.env` files and real customer records must never be committed.

## Railway deployment status

See `docs/DEPLOY_RAILWAY.md`. Railway supports the Next.js service, FastAPI service and PostgreSQL database in one project. **Do not deploy unrestricted public registrations or present banking/fulfilment as active.** A controlled HTTPS preview may be set up with `TP_COOKIE_SECURE=true`, signups disabled by default, a private/backend-only API address and security review.

## Testing, validation and known gaps

- Backend automated tests: unit/integration checks in `backend/tests/test_marketplace.py`.
- Frontend navigation: `python scripts/check_navigation.py`.
- Source review: `python scripts/doctor.py --full` after dependencies installed.
- Database upgrade: `alembic upgrade head` with a reviewed data backup.
- Full browser accessibility and Next.js production build MUST be completed on your computer; this environment had no access to the npm registry.
- **Email verification, MFA, KYB, compliant account policies, finance systems, payments, supplier systems and logistics services remain unfinished.** This release cannot be described as a fully production-safe banking system.

## Contributing and security

Read `CONTRIBUTING.md`, `SECURITY.md`, and `docs/OPERATING_MODEL.md`. Never share .env or database exports publicly. Use a private GitHub repository and review third-party dependencies before deploying any customer-facing service.


## October 2026 guided-trade update

- Public homepage is the default `/` route; the website never forces visitors to log in before reading the landing page.
- Trade request submission now redirects to `/pools?request=REQ-...` and calls a **private owner-scoped exact-match API**. Only approved and open pools with the same route, product, destination and a compatible requested minimum are presented.
- If no matching open pool exists, `Create a pool` opens the creation screen, prefilled from the request owned by the signed-in account. The new pool stays `PENDING_REVIEW` until permitted independent review; it never becomes a live financed order automatically.
- Account owners can browse all approved open pools or request eligibility review for an individual pool. Funding availability, supplier verification and real stock space are **not** guaranteed by this prototype.
- Enhanced narrated product-walkthrough video and English captions are on `/how-it-works/video`. Audio is generated narration of conceptual screens, not a recording of actual trade completion.
- `APP_ALLOWED_ORIGINS` contains exact permitted public frontend origins. Local Compose provides localhost defaults. Set it to actual HTTPS origins on Railway and enable secure cookies.
- Rule-based matching is operational against PostgreSQL-backed records. **Generative AI recommendations are not integrated with a live provider**. Linking an LLM provider requires data protection, secret management, model evaluation and consent design.
- Before publicly enrolling customers: independent penetration testing, login throttling, email verification, recoverable passwords, KYB, backup/restore drills, secure provider agreements, binding cancellation terms and operational support. No authorised partner bank payments or financing are present.

### Local commands after updating source

```powershell
Set-Location "$env:USERPROFILE\TradePool_Global_Platform"
docker compose config --quiet
docker compose up -d --build
docker compose ps
Invoke-RestMethod http://localhost:8000/health
```

The database schema is unchanged by this update, and existing users/requests are preserved when the existing Compose named volume remains intact.

### Narrated demonstration

`/how-it-works/video` serves an original narrated 1280×720 MP4 and matching English WebVTT captions. Chapter buttons jump to nine explained stages. It is a **concept tour**, not a video of real financial trades. `docs/VIDEO_TRANSCRIPT.md` contains its narration.

### Updating an already-running local TradePool project (preserving accounts)

Download `TradePool_Network_InPlace_Update.zip` and `Install-TradePool-Network-Update.ps1` to your Windows Downloads folder. From an ordinary VS Code PowerShell terminal run:

```powershell
Set-Location "$env:USERPROFILE\TradePool_Global_Platform"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\Install-TradePool-Network-Update.ps1" -ProjectPath "$env:USERPROFILE\TradePool_Global_Platform" -PatchZip "$env:USERPROFILE\Downloads\TradePool_Network_InPlace_Update.zip"
```

This patch works **in-place**, creates a Postgres dump and backups of replaced files, preserves `.env`, and does not delete the named database volume. Check the exact source of any downloaded PowerShell script before running it. If the build fails, use the backup folder and the included `Restore-TradePool-Network-Update.ps1` as documented in the release instructions. No Alembic schema migration is required for this patch.


## October 11 refinement: privacy-first pool application and video narration

- Open `http://localhost:3000/` first. The primary **Get started · Browse pools** button leads to reviewed public pools; account creation is not required for browsing.
- Approved pools show **available application places / full**, based on operator-configured intake limits and recorded pending requests. These numbers are not funded places or verified supplier stock.
- Open a pool without logging in and choose **Create account and continue** or **Sign in**. Successful authentication returns to that selected pool.
- Joining requires an account; the backend independently enforces this and the application limit. Pending applications are private and free to withdraw.
- Create pools using the structured catalogue; they remain **PENDING_REVIEW** and private until approved by an authorised operator, with pool publication disabled by default.
- `http://localhost:3000/how-it-works/video`: the old unintelligible embedded synthetic audio was removed. Press **Play with narration**, select an installed voice, **Test selected voice**, enable captions and choose chapters. The sound is generated using the browser/device voice and its quality varies.
- Optional Windows voice export: install ffmpeg (`winget install --id Gyan.FFmpeg -e` if available in your region), Python 3.12, and execute `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Build-TradePool-Windows-Narration.ps1 -ProjectPath $PWD.Path`. This uses your installed Windows TTS voice and generates `frontend/public/videos/tradepool-network-voiced-tour.mp4`; rebuild the frontend with `docker compose up -d --build frontend`. Studio-quality voice is not guaranteed by this offline method.
- Actual browser QA: optional `py -3.12 -m pip install playwright`, `py -3.12 -m playwright install chromium`, then `py -3.12 scripts/browser_smoke.py`. Inspect screenshots in `artifacts/browser`. See `docs/BROWSER_MOBILE_ACCESSIBILITY_QA.md`.
- The migration `cb20261011` is **additive** and preserves existing accounts and trade requests. The in-place updater backs up the database and changed files before updating source. The database must **not** be deleted to test the new UI.

## Production status

Review `docs/RELEASE_READINESS.md` before showing the site as a real service. Bank APIs, real finance, payments, supplier/KYB checks, fulfilment, email confirmation, MFA, password reset, audit/log monitoring and security testing remain incomplete. Security headers are only a baseline; do not launch for real customer money without legal and engineering approval.

## Owner Control Centre (2026-10-12 release)

This release adds `/owner`, `/admin/pools`, `/admin/accounts`, `/admin/activity` and `/pools/<reference>/edit`. Normal customer and supplier views remain linked; an operator never impersonates another account.

- **Sign in:** `/login` for everyone. Successful admin/owner login without another requested destination redirects to `/owner`. Log out from Owner Control Centre or Customer Dashboard.
- **Creator pool edits:** owner of `PENDING_REVIEW` pool can edit from dashboard. Reviewed pools are only editable by admins/owner.
- **Operator edits to an approved pool:** automatically moves the pool to `PENDING_REVIEW`, disables listing/applications and marks existing applications `RECONFIRM_REQUIRED`; new terms require re-acceptance once the pool is approved again.
- **Deletion:** pending proposals may be soft-deleted by creator; administrators may soft-delete another user's not-yet-executing pool only when no membership records exist. All operations are audited.
- **Admin staffing:** only an initial owner can grant/revoke staff admin roles; changes revoke the affected person's sessions. Initial owner assignment uses an explicit one-time server-console CLI (`app.bootstrap_owner`) and is never performed through public registration.
- **Railway:** see `docs/RAILWAY_OWNER_PRODUCTION.md` and each service's `railway.toml`. Production PostgreSQL must be provisioned separately; `APP_ENV=production` refuses SQLite. The backend uses automatic **pre-deploy Alembic migration**, with an isolated local Compose startup migration.

### Local validation

```powershell
# From the VS Code project root
# Docker Desktop must be running

docker compose up -d --build
docker compose ps
docker compose exec -T backend python -m alembic current

# First owner bootstrap (one time, trusted operator only)
$ownerEmail = Read-Host 'Email of YOUR EXISTING TradePool account'
docker compose exec -T backend python -m app.bootstrap_owner --email $ownerEmail --confirm SET-FIRST-OWNER
# Sign out, then sign in again at /login. The owner goes to /owner.

# Backend tests
cd backend
py -3.12 -m pytest -q tests
cd ..

# Frontend quality checks
cd frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
cd ..
```

**Do not execute first-owner bootstrap twice or use it to override an existing owner.** No KCB or other lender's live credit and payment integrations, supplier KYB, or trade fulfilment are connected. The site is suitable for controlled marketplace evaluation, *not* for real customer money or regulated banking operations.
