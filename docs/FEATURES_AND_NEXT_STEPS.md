# TradePool Network — feature and launch checklist (11 October 2026)

## Available in this update

- Default root landing page: plain-language description, sector photography, responsive navigation and a large preview of the narrated walkthrough.
- Narrated **2 min 10 sec** original concept video at `/how-it-works/video`; English WebVTT captions and 9 clickable chapters.
- Registration/login/profile with private PostgreSQL-backed account records (local beta only).
- Structured trade request form, selecting product/category, trade route, financing preference and budget.
- On submit, redirect to request-specific pool matching: `/pools?request=<owned-reference>`.
- Backend endpoint `/api/trade-interests/<reference>/matches` verifies ownership and matches only approved open pools of same route, product, destination and budget-minimum; no unauthorized personal data is returned.
- No compatible open pool: contextual **Create a pool** action, with product, route, destination and amounts prefilled from user's own saved request.
- Created pools are stored in PostgreSQL with `PENDING_REVIEW`, never automatically public or funded.
- Approved open pools accept *requests* to join; a full pool status is displayed if marked `APPROVED_FULL`. Existing software does **not** automatically confirm available purchase allocations or fully funded capacity.
- The previously distributed local-origin security fix is included, including exact permitted-origin setting for local Docker and future reverse-proxy configuration.

## Important limits: not live production banking

Despite a working local frontend/backend/database, this is still an independently operated concept. **Not yet available**: verified KYB/KYC, email verification, password recovery, MFA, real supplier onboarding and supply-capacity reconciliation, funded pool accounting, partner bank agreements or approved APIs, regulated payments, credit decisions, customs/document verification, live delivery integration, secure production audit operations. Paid customer funds must not be accepted through this release.

The rule-based exact matching engine is real and explainable. **A generative AI provider is not yet connected.** Prior to connecting an LLM: evaluate quality and injection resistance; obtain permission to use customer data; avoid sending bank/private personal data; arrange provider contracts and key management; restrict model to recommendations only; add opt-in and fallback.

## Remaining priority work for production deployment

1. Identity/security: verified email, MFA where appropriate, password reset, rate limits, recovery, session abuse and CSRF tests, independent security audit, breach monitoring.
2. KYB/supplier qualification, compliance, product restrictions, contract ownership and admin maker-checker review with audit log.
3. Proper capacity model: supplier MOQ, valid quotes, participant allocation, amount confirmed, full/closed statuses, expiry and withdrawal/cancellation terms.
4. Verified financial gateway: separate regulated partner bank bank integrations for accounts, credit/finance, authenticated payment, refund and reconciliation only after authorised commercial/regulatory approvals.
5. Independent trade execution, cargo/logistics and third-party evidence ingestion through trusted contracts and event-based workflows.
6. AI matching stage: safe optional semantic synonyms and ML rankers, carefully evaluated on real permitted product metadata; never let generative AI decide payments, credit or compliance.
7. Production readiness: rollback rehearsal, PostgreSQL backup and restoration test, migrations, observability, accessibility/WCAG review, integration browser tests, load tests and deployment to protected Railway staging.
8. Branding and legal approvals: check proposed **TradePool Network** name/mark and avoid representing this independent concept as an authorised any specific bank product until permitted.

## Checks run in packaging environment

- Backend pytest suite: 8 passing tests including private match ownership and full-pool exclusion.
- Frontend source parsed by TypeScript 5.8.3 parser (not a full `next build`).
- Internal navigation audit: 57 static links with no missing routes.
- Generated MP4 verified to have both audio and video streams, matching English captions generated, transcript included.
- ZIP CRC/integrity verification run after packaging.

**Not verified in this environment:** a full npm `next build`, running Docker against real local PostgreSQL or Railway deployment. Execute `docker compose up -d --build` and local browser checks before moving on.
