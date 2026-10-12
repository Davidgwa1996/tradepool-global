# TradePool Global — Phases A–E: Full Production Implementation and Operating Procedures

**Baseline date:** 12 October 2026  
**Starting evidence:** the owner demonstrated a Railway public frontend health endpoint reporting `frontend=ready`, `backend=ready`, `database=reachable`, and financial integrations disabled. A local backend test run reported 24 tests passing. This verifies connectivity and some code functionality only.  
**Purpose:** implement and independently prove a sustainable, secure commercial marketplace, not merely deploy a public page.

> **Mandatory rule for the release owner:** Every gate below requires an owner, environment, logs/screenshots or reports, an approval, and a rollback plan. Do not mark a feature LIVE because a button is visible. All monetary and legally regulated integrations stay OFF until written permissions and operational evidence exist.

## 0. Release governance and system boundaries

### 0.1 Required roles

| Role | Can do | Cannot do unilaterally |
|---|---|---|
| Founder / platform owner | Approve priorities, partners, policy and release decisions; access authorised admin views | Read customers' passwords; override finance law; erase dispute evidence without a defined legal basis |
| Release engineer | GitHub CI, migrations, Railway deploys, observability, rollback | Approve loans, release customer funds or self-authorise production access |
| Security and privacy lead | Threat model, audit review, legal/privacy controls, incident response | Declare a technical build a licensed payment product |
| Trade operations reviewer | Approve verified suppliers/pool information and material amendments | Move money outside approved PSP or bank settlement workflow |
| Finance/compliance partner | Credit decisions, regulated payment processing, AML/sanctions requirements | Treat an AI match as a credit approval |
| Supplier/manufacturer | Goods, quality evidence, warranties and agreed delivery milestone | Misrepresent stock, official manufacturer status or verification |
| Freight broker/clearing agent | Freight/cargo custody/clearance where authorised | Promise customs releases without KRA/KEBS obligations |
| Member | Update their profile/own pending proposals; accept terms and reviewed requirements | Edit others' pools, bypass checks or see other members' private details |

### 0.2 Environments and release rule

- **Local**: Windows Docker/VS Code, fictional accounts, non-production credentials.
- **Staging**: isolated Railway environment/DB/keys; fictional or properly consented test records; test integrations use provider sandboxes.
- **Production**: separate Railway Postgres/volumes, strong secrets, approved domain, secure owner provisioning. Changes from GitHub review and CI only.
- Add `.env` files to `.gitignore`; forbid secret tokens in source, logs, screenshots and issue trackers.
- Keep backend and Postgres private after verification; expose only the Next.js frontend unless a reviewed third-party integration requires an authenticated public callback.
- Put the **specific deployed Git commit SHA**, migration revision, approval ticket, date and rollback release in a release record.

### 0.3 Known baseline / immediate engineering audit

1. `docker compose ps`; backend `/health/ready`; frontend `/api/health/full`.
2. `python -m pytest -q tests` under `backend`; expected count is source-specific and may increase.
3. `npm install`, `npm run typecheck`, `npm run build` under `frontend`; **must pass**. The extracted source archive did not include a `package-lock.json`; generate and commit a reviewed lockfile, then consider changing Docker to `npm ci`.
4. Run Playwright tests in Chromium/Firefox/WebKit with mobile and reduced-motion scenarios.
5. Run `git diff --cached --name-only` before every push and inspect for secrets, database dumps and `.env`.
6. Independently validate migrations on an isolated PostgreSQL (not merely SQLite).
7. Inspect the exact production Git SHA and version; do not assume the code in this ZIP is the same as the currently deployed Railway commit.

---

# Phase A — Identity, authentication, authorisation and production security

## A1. Define the access and data model

**Deliver:** member, supplier, trade reviewer, support, auditor, admin and owner permissions documented in a matrix. A human should be able to sign in as a member, and an authorised operator should be able to access operations without impersonating other real people.

- Assign a stable immutable account ID; keep roles, verification and account state separate.
- A member can edit their own pending (or waiting-for-review) pool; other members cannot.
- An admin may revise reviewed pools under server-side controls; material terms require reapproval and applicants' explicit reconfirmation.
- An owner cannot silently rewrite historical prices or audit events.
- Sensitive operator actions require re-authentication/MFA and immutable audit logs.
- Provide explicitly labelled *demo personas* with fictional seeded data for investor walkthroughs, not unrestricted impersonation of actual customers.

**Acceptance:** tests for direct-object-ID guessing, horizontal/vertical privilege escalation, mass assignment, CSRF/origin failures, closed/expired sessions, role change and pool revision race conditions.

## A2. Secure sign-up and account recovery

**Build:** email verification with short-lived, one-use signed challenges; resend throttling; password reset with one-use tokens that expire; session invalidation on reset; email-change reconfirmation; verified contact and terms/consent recording; bot and credential-stuffing defences.

**Procedure:**

1. Choose a transactional email provider; establish verified sender domain, DKIM/SPF/DMARC, bounce handling and mail ownership. Enter keys **only** in Railway Variables.
2. Add migration tables `email_challenges`, `password_reset_challenges`, `consents`, `auth_security_events` (names illustrative; design constraints/indexes/retention before coding).
3. Implement email verification separately from KYB; a valid inbox is not proof that the business exists.
4. Validate redirect origins and one-time challenge consumption in a DB transaction; rate-limit per account/IP/network, balancing accessibility.
5. Implement session rotation after login and sensitive account change; mark refresh/signout semantics explicitly; HttpOnly+Secure+SameSite cookies and CSRF/origin checks.
6. Require admin and owner MFA, with recovery codes and offline owner-recovery governance. FIDO2/WebAuthn security keys or passkeys are preferred where supported.
7. Configure delivery queues and retries; alerts on high bounces/undelivered verification.
8. Run real HTTPS browser tests for signup, verify, login, reset, lockouts, owner/admin MFA, logout, closure and recovery.
9. Keep `ALLOW_BETA_SIGNUPS=false` in production until all onboarding gates pass, then enable through reviewed release control and limit first cohorts.

**Acceptance:** every sequence has positive, negative, expiry, replay and race-condition tests. No test passwords in logs. Request limits apply across replicas, not just in-process memory.

## A3. Business verification (KYB), sanctions and supplier controls

- Collect only required legal entity details, registered name, BRS/company evidence, contact roles, beneficial ownership where appropriate, product authorisations, tax/compliance identifiers, bank-account owner and lawful verification consent.
- Integrate an approved business/identity verification provider under contract with defined country coverage, data retention, cross-border transfer safeguards and human appeal pathways.
- Define review statuses: `SUBMITTED`, `NEEDS_DOCUMENTS`, `IN_REVIEW`, `VERIFIED`, `REJECTED`, `SUSPENDED`, `EXPIRED`. `VERIFIED` must include evidence, verifier/time and renewal rule.
- Sanctions/AML responsibilities depend on legal role and partner licence; appoint qualified compliance counsel. The platform must not itself claim bank-level AML certification by merely collecting documents.
- Restrict unverified suppliers from receiving binding orders or claiming manufacturer status; supplier relationship and beneficial ownership checks must be genuine.

**Acceptance:** false-document cases, interrupted provider calls, manual-review appeals, expiry/reverification, account closure, duplicate company identities, security of uploaded images and contracts.

## A4. Security, privacy and independent review

1. Establish a threat model, data map and policy owners.
2. Inventory routes, authorisation checks and public files; remove debugging and unneeded backend public exposure.
3. Apply security headers and a tailored CSP; upload allowlists/content scanning; dependency lockfile and patch cadence; secret scanning/SAST and SCA CI jobs.
4. Enforce TLS, least-privilege DB credentials, separate staff and app keys, credential rotation, encryption at rest/backup access as applicable.
5. Define privacy policies and data subject workflows (access, correction, erasure constraints, retention and incident response), review Kenya ODPC registration/obligations and other jurisdictions actually targeted.
6. Commission independent penetration/security assessment against OWASP ASVS 5.0 with a remediation report.
7. Run a customer-data exposure drill: one tenant must not see another tenant's pool application, uploaded identity documents, messages or support ticket.

**Phase A gate:** security lead approves threat model, verified onboarding, staff MFA, automated and independent security tests, privacy terms and real incident contacts. Owner signs release approval. No unrestricted signups until this is complete.

---

# Phase B — Database governance, backup, recovery and retention

## B1. Validate actual PostgreSQL and schema

1. Railway → project `mellow-transformation` → **production** → Postgres → Database; confirm tables and Alembic revision.
2. Do not manually create app tables. Compare Alembic `heads` with `current` from a controlled deployed backend session.
3. Confirm unique constraints on accounts, pools, applications and payment/event idempotency keys; measure indexed query plans for matching.
4. Introduce migrations via reviewed PRs; dry-run against *sanitised* production-like PostgreSQL first; take a backup before potentially destructive migrations.
5. Use connection pooling with bounded timeouts and managed restart behaviour. Ensure the app cannot silently fall back to SQLite in production.
6. Never put actual user passwords, tokens or raw identity images into debug snapshots.

## B2. Turn on three recovery layers

**Layer 1 — Railway snapshots:** production Postgres → Backups → choose daily and weekly (optionally monthly), check retention, create an initial manual snapshot. Backups are not presumed enabled without checking the dashboard.

**Layer 2 — Point-in-time recovery:** if available on your plan/configuration, enable WAL-based recovery and test restoring to a new sibling DB, not overwriting the active one.

**Layer 3 — Independent logical backup:** scheduled encrypted `pg_dump -Fc` stored in offsite object storage under limited access, with integrity checks, tested retention and key recovery. Never commit backups to GitHub.

**Run a drill:** restore a copy to an isolated PostgreSQL instance, run `pg_restore`, validate schema/migrations, compare representative non-sensitive counts, execute login/pool read tests using sanitized fixtures, check the backup encryption/key restoration and record elapsed time. Rehearse an application redeploy pointing at the *restored isolated* DB, then switch it back. **Do not experiment on the live production database.**

## B3. Recovery objectives and policies

Propose and have the business owner approve a measurable RPO (maximum data-loss window) and RTO (restoration window) per service; e.g. `RPO <= 1 hour`, `RTO <= 4 hours` **as draft targets only**, not current capabilities. Validate with timed drills. Quarterly restoration rehearsal, monthly backup evidence review, and emergency contact paths are sensible starting policies subject to scale.

Create written procedures for: accidental deletion, migration error, corrupted backups, provider outage, stolen staff credentials, lost encryption key, DNS misconfiguration, credential rotation and total region loss.

## B4. Data lifecycle and admin access

- Inventory personal and business data, lawful basis, retention period, deletion/legal hold and who can read/export it.
- Privacy requests must not indiscriminately delete ledger/contract records subject to legal retention or unresolved disputes; still restrict access and honour lawful requests.
- Separate operational customer activity from staff/security/audit history and financial records.
- Add operator approval and reason for bulk exports, guarded SQL consoles, controlled database roles and backup access logs.
- Prefer signed, time-limited object-storage URLs for larger files; do not keep unlimited uploads inside core PostgreSQL rows.

**Phase B gate:** snapshots enabled, independent backup policy live, *successful isolated restore with recorded RPO/RTO*, migration-runbook rehearsed and owner-approved privacy retention schedule.

---

# Phase C — Monitoring, notifications, reliability, load and operational support

## C1. Railway observability

1. Railway → production → Observability: create widgets for frontend/backend CPU, RAM, restart count, deployment failures, PostgreSQL storage and errors.
2. Dashboard metrics are infrastructure signals, not proof that payment, matching or pool operation is correct.
3. Enable Railway email/project notifications and authenticated webhooks for deployment crashes/failures. Verify their receiver rather than accepting arbitrary unauthenticated callbacks.
4. Pro resource monitors are plan dependent; use independent uptime/error monitoring regardless of plan.
5. Add external uptime requests to the public `/api/health/full` endpoint. Keep response contents limited to simple readiness; do not expose secrets, table names, versions or customer data to anonymous visitors.

## C2. Application instrumentation and alerts

Log structured events with UTC timestamp, service, request ID, account pseudonymous ID (not email when avoidable), route, action, latency, status, error classification and deploy commit SHA. Redact secrets and documents.

Alert categories:

| Severity | Signal | Response |
|---|---|---|
| P1 | Full health unreachable, data loss, suspicious admin privilege escalation | Page on-call immediately; freeze sensitive mutations; incident commander |
| P1 | Unauthorised pool/payment terms changed, suspected identity data breach | Disable affected operations, retain evidence, legal/privacy notification workflow |
| P2 | Elevated 5xx, DB timeouts, broken email verification, delivery of notification jobs failing | Engineer investigation with correlation ID and rollback option |
| P2 | Pool review queue stuck, supplier validation outage | Operator case escalation; show accurate customer status |
| P3 | Slow load, drift in AI match accuracy, minor UI regression | Scheduled issue and release |

Suggested, *unvalidated* thresholds: 5xx >1% for 10 min, p95 endpoint latency >1.5s for 15 min, 2 failed deployments in sequence, backup age >26h, and any confirmed cross-user authorisation incident. Adjust after baseline observation and SLO design.

## C3. Reliability and capacity

- Add synthetic user journeys (home, catalogue, read approved pools, test account in staging). Do not continuously run write tests against production.
- Test 10/50/100 concurrent read requests, then controlled write concurrency in isolated staging with realistically sized Postgres; verify duplicate application prevention, pool-capacity constraints and idempotency.
- Simulate Postgres outage, slow database, expired secrets, AI provider 429, supplier quote timeout, network errors and failed migrations. Confirm degraded behaviour is clear and protected.
- Apply zero-downtime/maintenance policies appropriate to migrations; start/stop of services must not run uncontrolled simultaneous destructive migrations.
- Set app and vendor timeouts, capped retry with jitter, circuit breakers and DLQ for asynchronous jobs.
- Require queues/jobs for emails, supplier updates, AI enrichment and external partner webhooks; use outbox/idempotency to prevent duplicate side effects.
- Ensure AI/model failure cannot prevent users browsing known approved data or grant bypassed access.

## C4. Support and content management

- Staff dashboard needs account verification queue, reviewed pools, supplier onboarding, CMS drafts/publishing, audit and alerts, complaint tickets, partner events, queue status and policy change tracking.
- Define support hours, first response targets, operator escalation tree, abuse-report route, owner backup access and partner emergency contact.
- Public informational pages must honestly distinguish prototype/preparatory workflows from live execution.

**Phase C gate:** uptime alerts actually tested, incidents/alerts routed to humans, staging load thresholds met, recovery drills passed, support rota active and production change/rollback recorded.

---

# Phase D — Verified, explainable AI and intelligent matching

**Do not pick a single model based only on the marketing label 'best AI'.** Use a model-agnostic, measured architecture: a retrieval layer for product semantics, a reasoning model for explanation, deterministic policy checks and mathematical optimisation for compatible pools. Choose deployed models by precision, safety, latency, cost and data-governance tests.

## D1. Foundation: trusted data, not invented suppliers

Records required: taxonomy, individual product SKUs/specifications, weight/CBM/UOM, origin/destination, permits, supplier KYB and capacity, quote timestamps/expiry, lead times, application commitments, documented delivery and performance, tariff/FX provenance. Every answer must distinguish **verified**, **stale**, **estimated** and **not available**.

Seed a labelled evaluation set using consented, realistic but anonymised Kenya import/local/export scenarios: exact duplicates, synonym matches, wrong product grades, wrong currencies, Mombasa/Nairobi route differences, hazardous incompatibilities, out-of-date stock, misleading quotations and payment fraud attempts.

## D2. Intelligent matching pipeline

```text
Member selection -> structured catalog + specifications
    -> compliance and route gates (hard reject invalid)
    -> product normalisation / synonym understanding
    -> embedding / semantic search over VERIFIED records
    -> candidate pool filtering: product, route, location, budget, time, status
    -> deterministic capacity/constraints + optimiser
    -> grounded AI explanation and confidence/reasons
    -> human/customer decision + immutable decision provenance
```

**Do not** let an LLM fabricate active pool IDs, override KRA/KEBS classifications, assert financing eligibility, declare supplier KYB passed or release funds. Only authenticated authorised API endpoints may retrieve private tenant data. Audit model versions, prompt/templates, evidence IDs and evaluation outcome.

## D3. Recommended modules and sequencing

| Module | Build | Completion proof |
|---|---|---|
| Catalogue intelligence | Controlled language/units normalisation; exact/fuzzy retrieval; embeddings indexed against verified SKUs | Known synonym evaluation with false-match limits |
| Pool compatibility | Hard route/product/HS/safety/budget checks; no cross-supplier mixing where prohibited | Scenario tests including incompatible consolidation |
| Pool formation | Integer/linear optimisation for committed quantity/kg/CBM and all-in price cap | Solvable/infeasible cases checked against a reference solver |
| Supplier discovery | Verified suppliers, authorised distributor evidence, quote freshness, performance and conflicts | Every recommended supplier exists as an approved, traceable record |
| Landed-cost estimator | FX provenance, HS/tariff lookup, KRA/KEBS requirements, freight, insurance, tax/clearance and Nairobi delivery | Reconciled quote-to-invoice deviation report |
| Document intelligence | Extract invoice/quotation/CoC/packing list with human review and file safety checks | Correct extraction, rejection/uncertainty and anti-fraud tests |
| Anomaly detection | Duplicate invoices, divergent supplier prices, unusual approved-pool edits | Calibrated precision/recall, appeal/false-positive review |
| AI explanation | Server-side model with grounded retrieved citations, structured output and restricted vocabulary | No fabricated pool IDs or claims on hold-out tests |

## D4. Vendor/model selection and operational safeguards

1. Evaluate available API models on controlled tasks rather than assuming any one is universally best; keep vendor/provider switchability.
2. Contract for data processing, retention, geographic processing and support. Do not send private KYB/credit documents to third-party models without lawful purpose and contracts.
3. Store AI keys in Railway backend or a dedicated worker, never frontend `NEXT_PUBLIC_*` variables. Keep a staging key separate.
4. Set strict token budgets, rate limits, timeouts, user quotas, spend caps and zero-copy logging where sensitive data is involved.
5. Have an allowlisted output schema (`pool_id`, `match_reasons`, `constraints`, `confidence`, `source_versions`) validated server-side. Ignore invalid or unknown IDs.
6. Add prompt-injection/red-team tests using untrusted supplier descriptions/docs; tools only read allowed data, and any commercial action requires independent approval.
7. Cache embeddings and version them; expiry and revocation of supplier data must invalidate stale results.
8. Monitor top-k retrieval precision, recall, hallucination/fabrication rate, grounding coverage, costs, p95 latency, abuse, drift and harmful rejections.
9. Compare AI vs existing rule engine in **shadow mode**; do not show new recommendations widely until acceptance passes.
10. Roll out to a limited cohort with a feature flag and a one-click kill switch back to deterministic-only matching.

**Draft acceptance targets (not current measurements):** 100% authorised candidate IDs, 0 verified fabricated live pools in critical evaluation set, 100% policy rejection of explicitly banned/incompatible route pairs, reproducible top-k accuracy above owner-approved baseline, clear explanation sources, tested AI-provider outage fallback, controlled spending and satisfactory privacy/security review.

**Phase D gate:** real authorised model/vendor and data feeds, verified match sources, evaluation report signed by product/security/trade leads, production shadow test and rollback plan. The present source does not meet this gate.

---

# Phase E — Supplier, finance, payment, shipment and proof-of-delivery execution

## E1. Legal and organisational perimeter first

- Confirm platform legal entity/registration, terms, responsible services and necessary licensing. Seek qualified Kenyan legal counsel and written contracts with banks/PSPs/financiers, traders and logistics operators.
- Avoid presenting the platform as a merchandise trader, importer of record, escrow or payment institution unless its legal structure and authorisations actually permit those roles.
- Contractual service boundaries must name the importer/exporter of record, seller, freight forwarder, customs clearing agent, buyer, insurer, fund custodian, credit provider and platform operator.
- Record a responsible accountable party for every state transition; never leave the last step as simply “someone will deliver”.

## E2. Commercial pool eligibility

Pool attributes: controlled category/SKU, compatible identical goods or legally allowed homogeneous cargo, measured UOM (kg/CBM/cartons/units as appropriate), tolerance, quality grade, origin, route, destination, terms, quote expiry, risk flags, minimum order quantity, target, capacity, pool expiry, enrolment lock date, payment cut-off, cancellation and refund policy. Separate *interested* members, *approved* members and *financially committed* members.

Pre-commitment formula (illustrative, not an estimate):

`All-in KSh = supplier goods + freight + cargo insurance + compliance/inspection + applicable duties/taxes/levies + customs/clearing + local transport/storage + lawful platform/partner fees + transparent contingency.`

An eligible pool opens to binding trade only after documented supplier price/capacity, lawful cost/tax calculation, total commitments, schedule, partner responsibilities and terms pass approval. Do not deduct arbitrary undisclosed fees.

## E3. The import workflow (foreign origin → Kenya)

1. Buyer selects exact goods, weight/CBM/specs, China/other sourcing location, mode, destination gateway and final delivery location (e.g. Nairobi).
2. Verify supplier legal identity/authorisation and product type; request a signed/validated quotation specifying Incoterms, packing and MOQ.
3. Establish product HS/conformity and restrictions. Confirm applicable KEBS PVoC/CoC, commercial invoice, COO, packing list, shipping bill and KRA/Kenyan rules with a licensed clearing agent.
4. Get priced sea/air/road route, cargo insurance, local clearance, terminal and delivery estimates from contracted counterparts; recalculate before commitment.
5. Apply compatible pool matching and capacity optimisation. No mixed prohibited/high-risk cargo to fill space.
6. Send each buyer a binding specification, all-in cap, price risk, lead time, withdrawal/refund policy and who receives funds.
7. Perform KYB/identity and required regulated partner AML/sanctions checks; bank/PSP independently validates its authorised role.
8. Approved payment provider collects committed funds and issues reconciled receipts. TradePool does not itself take custody of money without lawful authority.
9. Upon conditions precedent, authorised payment institution releases deposit/milestone funds in accordance with written contract and documentary evidence—not an LLM suggestion.
10. Supplier manufactures/picks/inspects and produces required docs. Operator and independently contracted agent verify milestone status.
11. Forwarder/carrier confirms handover, bill of lading/AWB, movement and ETA. Events use carrier sources and signed identifiers.
12. Clearing agent handles KRA/KEBS declarations, inspection, taxes and release. Report exception reason/document requests immediately.
13. Insured partner transports to Nairobi or agreed destination; consignee signs goods-received / delivery proof, exceptions recorded with photos where permitted.
14. Reconcile money, fees, disputes, refunds/claims and supplier performance. Close only after authorised final account settlement and customer acceptance or documented dispute.

## E4. Buy Local, Export, Supply and Contract variants

**Buy Local:** verified Kenyan supplier quote → buyer/pool approval → licensed collection/settlement → delivery note and local transport proof → customer acceptance/claims. Domestic taxes and consumer/procurement laws still apply.

**Export:** Kenyan seller + vetted overseas buyer → export quality/docs and permits → customs agent/forwarder → approved international payment security (where available) → proof of receipt → reconciliation. Export control and buyer country entry rules depend on products.

**Supply:** verified supplier onboarding → controlled RFQ → capacity and price response → buyer acceptance → delivery and payment via authorised rails → dispute/ratings. A paid supplier listing cannot silently create preferred ranking.

**Contract:** verify legitimate LPO/contract and issuer → validate project/material budget and procurement authenticity → optional referral to independently regulated financiers; credit only after lender decision → supplier material order under signed milestones → deliverables verified by contracting party → repayments by lawful financing contract. No universal loan approval promise.

## E5. Payments, reconciliation, exceptions and accountability

Required ledger concepts: `payment_intent`, provider payment event/webhook, `settlement_instruction`, `milestone_evidence`, `invoice`, `refund`, `dispute`, idempotency key, reconciled transaction, authoriser. Use unique constraints and provider callback signature validation. Never mark paid merely because a frontend button was clicked.

**State machine** (business rules and contracts must determine exact states):

`DRAFT → REVIEW → QUOTE_VERIFIED → OPEN_FOR_APPLICATIONS → APPROVED_TO_COMMIT → COMMITMENT_FUNDED (external provider attests) → PURCHASE_ORDER_PLACED → PRODUCED/INSPECTED → IN_TRANSIT → CUSTOMS_CLEARED → OUT_FOR_DELIVERY → DELIVERED/ACCEPTED → RECONCILED/CLOSED`.

Include exception paths: quote expired, pool unfilled, rejected identity/KYB, payment failed/duplicated, FX movement, supplier substitution, shortage/damage, customs hold, missing documentation, freight delay, partial delivery, chargeback, fund refund or legal dispute. Each path needs owner, deadline, user message, evidence and safe rollback/refund policy.

## E6. Commercial pilot and release gate

1. Choose one genuinely narrow category (compatible domestic trade first).
2. Sign supplier/partner service agreements and verify insurance, quality and obligations.
3. Run a controlled no-custody pilot with test/authorised low-value transactions where legally appropriate; independent partner holds funds.
4. Monitor actual source-to-quote-to-delivery milestones, support costs, dispute rate, price savings and retention.
5. Expand to controlled Kenya imports after validated classification and customs integrations.
6. Introduce financing and export only through relevant authorised partners and documented country/product controls.

**Phase E gate:** signed real partners, approved legal perimeter, real test transaction and refund/reconciliation evidence, verified fulfilment, audit, customer complaint process, insurance/liability decisions and legal release signoff. The current deployed prototype does not meet this gate.

---

# Final launch and audit procedure

## Launch L0 — Investor demonstration (now possible once publicly checked)

Share the current public HTTPS site as a **cloud-hosted prototype**. Test all public pages and mobile devices in incognito; watermark fictional experiences clearly; do not suggest live traders, banks or guaranteed finance. Use `docs/INVESTOR_BRIEF.md` and the Readme.

## Launch L1 — Secure informational public site

Complete frontend build, browser/mobile accessibility pass, domain/HTTPS, accurate legal/privacy contact, health monitoring, backups and admin-only CMS/maintenance governance. Signup can remain off; never enable financial buttons prematurely.

## Launch L2 — Approved account/pool marketplace

Pass Phase A/B/C; verified sign-up and support; real candidate pool correctness; review rules; dispute and cancellation; supplier onboarding where needed; support staffing. Publish clear `platform != fund custodian` terms.

## Launch L3 — AI-assisted verified marketplace

Pass Phase D; show honest source evidence, model limitations and an opt-out where appropriate. Continue blocking AI-driven credit/disbursement approval.

## Launch L4 — Real regulated commercial execution

Pass Phase E, all licences/contracts and money-handling checks, tested settlement and proof-of-delivery. Announce this only after the signed release record exists.

## Sources to consult and re-check immediately before launch

- Railway domains and DNS verification: https://docs.railway.com/networking/domains/working-with-domains
- Railway backups and restore: https://docs.railway.com/volumes/backups and https://docs.railway.com/guides/postgres-backups-restores
- Railway observability and webhooks: https://docs.railway.com/observability and https://docs.railway.com/observability/webhooks
- OWASP ASVS 5.0: https://cornucopia.owasp.org/taxonomy/asvs-5.0
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework
- Kenyan Office of the Data Protection Commissioner: https://www.odpc.go.ke/
- KRA import clearance: https://www.kra.go.ke/individual/importing/learn-about-importation/how-to-import
- KEBS PVoC: https://inspection.kebs.go.ke/pvoc-applications/

**Document control:** Owner and engineering/security/trade reviewers must sign and date actual acceptance evidence. This document is a plan and operational standard, not a claim that Phases A–E are complete.
