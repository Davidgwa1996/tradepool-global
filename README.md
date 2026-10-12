# TradePool Global

**Trade together. Reach further.**  
**Find goods · Join the right pool · Track the process**

> **Project status (12 October 2026): Cloud-deployed marketplace prototype, not a live regulated trading, lending or payment service.** A user-operated health check has confirmed that the Railway-hosted Next.js frontend reaches FastAPI, which reaches PostgreSQL. The source provides a substantial marketplace workflow. Full public-onboarding security, AI supplier intelligence, actual financial transactions and shipment delivery are **not yet implemented or approved**. No bank, manufacturer, carrier or government body is implied to be a partner.

**Railway-listed branded address:** https://tradepoolglobal.com/ — displayed by Railway CLI on 12 October 2026; independently verify DNS, HTTPS and public homepage reachability before sharing it as live.  
**Previously confirmed Railway-generated address:** https://frontend-production-6fe0.up.railway.app/ — keep as a fallback only while it is still configured and reachable.  
**Code:** Private GitHub repository, `Davidgwa1996/tradepool-global` (verify deployment branch/commit in Railway before assuming this ZIP is deployed).  
**For an investor presentation:** begin with this README and [Investor Brief](docs/INVESTOR_BRIEF.md).  
**For an engineer or implementation partner:** read the [Phases A–E Release Runbook](docs/PHASE_A_TO_E_IMPLEMENTATION.md), [AI Architecture](docs/AI_INTELLIGENCE_ARCHITECTURE.md), and [Release Acceptance Matrix](docs/RELEASE_ACCEPTANCE_MATRIX.md).

**Current operational note:** Railway CLI shows the `frontend` service as `Sleeping`, while Backend and Postgres are `Online`. Check and, for an always-available public frontend, disable the Railway service's Serverless mode under **Settings → Deploy → Serverless**, then redeploy. Public custom-domain reachability must be rechecked. See [Final Go-Live and GitHub Release Procedure](docs/FINAL_GO_LIVE_AND_GITHUB_RELEASE.md).

## 1. The idea in plain English

Large buyers often source products more cheaply because they purchase substantial quantities. Smaller traders and businesses may lack the money, trusted contacts or shipping volume to get comparable access. TradePool Global is designed to bring compatible demand together while keeping each customer's identity private from other participants.

**Example (illustrative, not a live offer):** A Nairobi retailer has KSh 200,000 for an import from China. They choose the product category, detailed specification, country of origin, shipping mode and Nairobi delivery destination. The system checks reviewed pools for compatible products and routes. If one is accepting applications, the retailer can request a place after signing in. Otherwise, they can create a private pool request to be reviewed. An accepted place is **not yet a purchase**, nor a guarantee that KSh 200,000 is enough. A later controlled execution service must verify all costs and commitments before money is collected.

TradePool is **not** a product-advertisement board and is **not** itself a bank, carrier, customs agent, licensed payment provider or commodity trader. It is intended to be a structured matching, coordination and transparency layer, operated with properly authorised commercial partners.

## 2. Who it serves: five clear routes

| Route | Who it serves | What they do | What the platform should show |
|---|---|---|---|
| **Import** | Kenyan retailers, wholesalers, manufacturers and other importers | Source specified goods from overseas for delivery into Kenya | Source country/place, compatible pool, transport mode, Kenyan gateway, all-in cost estimate, final destination, verification and milestones |
| **Buy Local** | Kenyan shops, schools, restaurants, institutions and other buyers | Purchase within Kenya alone or through a compatible buying pool | Kenyan supplier region, delivery city, quantity/weight, pool slots and validated quotations |
| **Export** | Kenyan farmers, manufacturers, cooperatives, processors and exporters | Supply overseas buyers through verified channels | Kenya loading/exit point, destination country, buyer and trade-document checks |
| **Supply** | Verified farmers, factories, wholesalers, distributors and service providers | Respond to suitable purchase requirements | Specifications, quantities, location, qualification and RFQ status |
| **Contract** | Businesses with genuine awarded purchase orders, LPOs or contracts | Find materials or explore regulated financing/referral for fulfilment | Contract evidence, delivery obligation, supplier requirements and independent finance assessment |

A business can qualify for multiple routes. The current implementation provides structured routes and catalogue selections, but it **does not yet confirm live suppliers or order fulfilment**.

## 3. The customer journey

1. **Explore without an account.** See the landing page, routes, catalogue and eligible publicly approved pools. Other users' private details are hidden.
2. **Choose a trade requirement.** Select the route, product, specifications, location, dates and budget. Most fields use guided options; an `Other` choice can request a more detailed description.
3. **Choose a funding preference.** Self-funded, partly financed or requesting full third-party finance. This is a preference, **not a loan approval**.
4. **Match against eligible pools.** Existing logic checks compatible product, route, destination, budget and, where available, international route details. It never invents a live pool.
5. **Apply or create.** After signup/login, request a place in an approved pool, or create a pool that enters review. An application vacancy is not confirmed inventory.
6. **Operator review.** A permitted operator checks the proposal. An admin can edit subject to rules; material edits after approval require re-review and applicant reconfirmation.
7. **Future verified execution.** Before any order becomes binding, partners must validate quotations, all-in landed cost, supplier credentials, contracts, allocation and funding.
8. **Future fulfilment and delivery.** Only approved and properly licensed partners will execute supplier payments, freight, customs and customer delivery; a shipment timeline must be based on actual partner events, not AI-generated estimates.

**Critical privacy rule:** Members of a pool do not automatically gain each other's personal details, banking credentials or direct messaging access.

## 4. How TradePool is intended to make money

Revenue design is **proposed and subject to contracts, cost analysis and legal review**, not a confirmed fee schedule:

- Transparent platform-service fees for valid matching and reviewed commercial access, disclosed before purchase.
- Supplier-side discovery/subscription or approved lead fees, with conspicuous conflict-of-interest and recommendation labelling.
- Fees for verified sourcing coordination, contract administration or optional premium workflow services, delivered by entities authorised to provide them.
- Referral/introducer revenue from regulated financiers or fulfilment partners only when legally permitted, contractually approved and disclosed; never present referrals as guaranteed credit.
- Charges for cancelling a pool only if legally valid, contractually agreed, proportionate and disclosed upfront; there is no blanket assumption that a customer always pays to withdraw.

**Payment design for future releases:** Customers must see a complete KSh cost breakdown (goods, freight, insurance, applicable duties/taxes/levies, conformity, clearance, transport, platform/partner fees and reserves) before committing. Money should be collected and held only under a lawful arrangement with an authorised bank/PSP/escrow or other regulated partner—not in an arbitrary platform wallet. Milestone releases require objective documents, approval rules, reconciliation, refunds and dispute handling. TradePool must not be described as importing or trading goods as principal unless its legal entity and licences allow it.

## 5. The core differentiator — and the limits of novelty claims

TradePool aims to unify **guided Kenyan local sourcing + compatible group buying + international routing + private participation + financing readiness + explainable intelligence + execution visibility** in one account workflow. Similar components exist in other trade, B2B sourcing, logistics and financing platforms. **Do not claim that no comparable service exists without a dated competitive landscape and patent/prior-art assessment.** Novelty, intellectual property and economic advantage require independent verification.

## 6. Technology and architecture

| Layer | Source implementation | Purpose |
|---|---|---|
| Public/client website | Next.js 16, React 19, TypeScript, Tailwind CSS 4, Motion for React, Lucide | Responsive site, forms, private dashboards and motion experiences |
| Web application/BFF | Next.js route handlers | HttpOnly-session handling, origin checks and controlled backend proxying |
| Business API | Python 3.12, FastAPI, Pydantic | Registration, login, ownership, pools, requests, operator actions and catalogue |
| Persistence | PostgreSQL 16, SQLAlchemy 2, Alembic, Psycopg 3 | Accounts, session hashes, pool records, requests, reviews and audit events |
| Passwords | Argon2 | Password hashing; this is not an identity-verification service |
| Cloud infrastructure | Railway frontend, backend and Postgres (separate services) | HTTPS, private backend traffic and persistence |
| Source and CI | GitHub, automated checks, Dependabot proposals | Change control; not unchecked AI self-modification |
| Intelligence (future) | Hybrid deterministic rules + embeddings + evaluated LLM explanations + optimisers | AI-assisted suggestions anchored to verified records |

**Verified cloud connectivity on 12 Oct 2026 (based on user-run diagnostics):** `/api/health/full` reported `frontend=ready`, `backend=ready`, `database=reachable`, `financial_integrations=disabled`. This does **not** verify the production signup and trade lifecycle. Live production configuration and data should be checked again after every release.

```text
Customer browser
      │ HTTPS
      ▼
Railway Next.js frontend ── private HTTP ──► Railway FastAPI backend
                                                   │ private DB URL
                                                   ▼
                                            Railway PostgreSQL
                                                   │
                                             backups + audit

Future reviewed integrations (NOT LIVE): verified AI supplier feeds,
identity/KYB, regulated payment/financing, freight and customs events.
```

## 7. Current functionality vs. future work

**Source code includes:** public site and five routes; 23 marketplace categories; signup/login (feature-gated); profile updates and controlled closure; owner/admin role controls; pool browsing, proposal, edit, deletion/closure under rules and applicant reconfirmation; request-to-pool matching; in-app notices; CMS drafts/images under an operator flag; structured import/export route fields; audit events; database migrations; some CI/security/browser/recovery scripts.

**Not yet completed or verified:** production email confirmation, account recovery, owner/staff MFA, identity/KYB integration, supplier verification, commercial availability, actual AI provider and evaluations, live landed-cost tariffs/FX, participant payment/escrow/settlement, regulated lending, order purchase and freight/customs/delivery event APIs, external security assessment, approved privacy/legal terms and live end-to-end load/restore drill. These remain **release blockers for unrestricted trading**.

## 8. Local development — exact steps

### Prerequisites

- Windows 10/11 + VS Code + Docker Desktop (WSL 2/Linux containers), or a compatible Docker host.
- Git; Node.js 24 and Python 3.12 if using host-side build/test commands. Docker can supply the runtimes for services.
- No production passwords, API keys or bank credentials in this repository.

### Directory structure

```text
TradePool_Global_Platform/
├── README.md                 # this explanation and setup guide
├── backend/
│   ├── app/                  # FastAPI routes, auth, models and business logic
│   ├── alembic/              # database migration history
│   ├── tests/                # backend automated checks
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/app/              # Next.js pages and API handlers
│   ├── src/components/       # accessible UI, product/journey motion
│   ├── public/               # photographs, logos, captions, demo media
│   ├── Dockerfile
│   └── package.json
├── docs/                     # investor, AI, operations and launch references
├── scripts/                  # browser QA, recovery, deployment read-only checks
├── .github/workflows/        # existing CI and browser/security jobs
├── compose.yaml              # local-only containers and PostgreSQL volume
└── .env.example              # variable names only; no real secrets
```

### Install and start

Run from the extracted project root in **VS Code → Terminal → PowerShell**:

```powershell
Copy-Item .env.example .env
# Edit .env and provide a unique strong LOCAL_DB_PASSWORD and other local settings.
code .env
docker compose config --quiet
docker compose up -d --build
docker compose ps
Invoke-RestMethod 'http://localhost:8000/health/ready'
Start-Process 'http://localhost:3000'
```

**Local website:** `http://localhost:3000` · **Local backend documentation:** `http://localhost:8000/docs` · **Local backend readiness:** `http://localhost:8000/health/ready`. Compose is for local development, not a production money-holding service.

### Test from the project root

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
Set-Location .\backend
..\.venv\Scripts\python.exe -m pytest -q tests
Set-Location ..
Set-Location .\frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
Set-Location ..
py -3.12 .\scripts\browser_smoke.py --browsers chromium firefox webkit
```

Browser QA also requires `py -3.12 -m pip install playwright` and `py -3.12 -m playwright install chromium firefox webkit`. Some integration tests create **fictional** local records. Read their help flags before running them; never run local write tests against real production.

The source archive as received **does not contain a lockfile**. Generate, review and commit `frontend/package-lock.json` from a successful local install; then consider updating builds to use `npm ci` and locking verified dependencies. `npm install` is required until that change is implemented.

## 9. Production environment variables

**Backend Railway service:** `DATABASE_URL` (reference production Postgres), `APP_ENV=production`, strong `RATE_LIMIT_PEPPER` (>=32 characters), `PORT=8000`, `CORS_ORIGINS` (the production HTTPS origin). `ALLOW_BETA_SIGNUPS`, `ALLOW_POOL_PUBLICATION`, `ENABLE_ADMIN_CMS` should remain `false` until their respective security and business gates pass.

**Frontend Railway service:** `API_BASE_URL=http://tradepool-global.railway.internal:8000` **only if that remains the confirmed private hostname**, `PORT=3000`, `NODE_ENV=production`, `TP_COOKIE_SECURE=true`, `APP_ALLOWED_ORIGINS` set to the actual public HTTPS origin. Prefer a Railway service reference when verified. Never put a Postgres password in the frontend.

**Database:** Railway-generated connection credentials only. Do not expose Postgres publicly or commit `.env`. The schema is applied via Alembic; ensure each migration runs once per release and has a review/rollback plan.

See [Railway Domain & Operations](docs/RAILWAY_DOMAIN_AND_OPERATIONS.md) for exact dashboard steps and the site-name migration.

## 10. Safety, compliance and operational ownership

- **Customers** own their submitted trade requirements and can manage their own eligible pending pools.
- **TradePool operator** manages platform admission, approved data, reviews, support, audit trails, privacy, pricing disclosures and partner coordination. It does not automatically hold or trade customer funds.
- **Supplier or manufacturer** warrants authenticity, quantity, quality, packing and fulfilment under its signed agreement.
- **Licensed broker/agent/carrier** handles its legally designated customs, transport and custody obligations.
- **Bank/regulated PSP or lender** independently controls authorised funds, reconciliation, disbursements or credit underwriting; no licence or banking partnership is assumed.
- **Customer** receives transparent stages, documents, contingencies and a dispute route. AI advice is never substituted for a verified commercial/legal decision.

Production operation requires data protection governance (including a Kenya ODPC assessment), security testing, incident-response procedures, contracts, support staffing, accessible privacy/terms and carefully controlled record retention. A privacy-friendly page is not the same as meeting these obligations.

## 11. Who owns the next milestone?

| Phase | Completion evidence required |
|---|---|
| **A — Identity/security** | Verified emails, resets, MFA, threat model, isolated access and independent app security assessment |
| **B — Data/recovery** | DB backup schedules, tested encrypted offsite backups, isolated restore and retention/DPIA decisions |
| **C — Operations** | Uptime alerts, error tracing, audit/abuse monitoring, incident runbooks and production load acceptance |
| **D — Intelligence** | Verified source feeds, evaluated ranked matching, confidence calibration, explanations and AI guardrails |
| **E — Execution** | Signed counterparties, approved payments, finance, terms, customs/freight integrations, reconciliation, proof of delivery |

**See the detailed [A–E Implementation Runbook](docs/PHASE_A_TO_E_IMPLEMENTATION.md) and [Acceptance Matrix](docs/RELEASE_ACCEPTANCE_MATRIX.md).** Mark a phase complete only with its evidence, not by its appearance on the landing page.

## 12. Running and checking the public deployment

Read-only check against the current temporary address:

```powershell
py -3.12 .\scripts\verify_public_release.py --base-url https://tradepoolglobal.com
```

It confirms the public homepage and `/api/health/full`; it does not create users, verify sensitive operations or prove security sign-off.

For a **brand-owned domain**, follow [Domain & Operations](docs/RAILWAY_DOMAIN_AND_OPERATIONS.md). Never present a domain as purchased or deployed until it actually resolves to the verified frontend with HTTPS.

## 13. Scope, licensing and contact

This repository is a technical and investment-evaluation project. It has no implied endorsement from KCB or other financial institutions. Ownership and licensing follow the repository's `LICENSE` and applicable agreements; don't assume a prospective commercial partner has agreed to use the source.

**Investor inquiries:** use the website's Contact page or the company contact channel once officially published. Avoid posting a private personal email/password or hypothetical bank-partner identity in this README.
