# TradePool Global: verified scope and production readiness (2026-10-11)

## Implemented and testable locally
- Profile changes limited to the authenticated account; business identity edits reset verification to UNVERIFIED.
- Account closure requires current password and typed confirmation, revokes sessions and blocks reopening with old session. Pending proposals are cancelled. Closure is refused for unresolved approved pool ownership or active applications.
- Existing pending-pool deletion is owner-only and audit-retained. The owner may close a pool before execution (pending-review, open or full, if no binding commitments); eligible applicants receive an in-app notification. Approved pools cannot be silently deleted, and production execution commitments will require additional contractual guards.
- Auth attempt rate limiting persists short-lived hashed identifiers in PostgreSQL; login/signup covered. Ingress-level rate limiting is **still required**.
- Local in-app notifications; external email/SMS not yet configured.
- Admin-only image upload (up to 1 MiB; validated JPEG/PNG/WebP), draft/publish/edit/remove website sections; content stored in PostgreSQL for pilot use. `ENABLE_ADMIN_CMS` defaults off outside local Compose.
- Basic database readiness, request correlation headers, and structured message logging.
- Frontend visual cards, responsive design stylesheet, client-side profile and content UI.

## Before real public production
1. **Identity**: choose and contract an approved identity/KYB provider; independent business verification, beneficial ownership, sanctions/PEP screening, email verification, MFA, password-reset flows, and re-verification on material changes. Do not treat an UNVERIFIED profile as a verified trade participant.
2. **App security**: professional threat model, authenticated role-based route tests, independent penetration testing, SIEM, WAF/IP throttling, MFA for administrators, session review controls, vulnerability and dependency scans, security headers/CSP with Next.js nonces, secrets rotation and incident response.
3. **Database**: private network, protected access, encrypted backups, separately stored backups, measured retention/deletion periods, successful restore **into a nonproduction database**, point-in-time recovery plan, backup frequency and RPO/RTO approved by operator.
4. **Operations**: uptime checks separate from Railway *deployment* readiness checks; central logs/metrics/traces, alerts, SLOs, availability review, data incident procedure, service dependency timeouts/retries, queue and reconciliation strategy.
5. **Integration / resilience**: run full Next.js `npm ci` + `npm run typecheck` + `npm run build`, Playwright mobile/desktop tests, PostgreSQL-specific concurrent pool-capacity tests, load, soak, resilience, disaster recovery and backup-restore drills. Validate on actual Railway staging configuration.
6. **Product / regulated**: verified partners, genuine suppliers and inventory, commercial eligibility, pool commitment state machine, approved finance partners, no unlicensed custody, AML/CFT, payment and KYB authorisations, legal contracts, actual logistics event providers and exception handling.
7. **Content**: switch uploaded images from PostgreSQL BLOB to private object storage/CDN with image-processing scanning and signed editorial workflows before scale. Moderation and copyright review required.

## Important warnings
- The existing rate limiter is a basic database-backed prototype; it is not a substitute for network-edge protection.
- Closing an account does not instantly physically erase all rows. Audit and compliance retention require approved policy and privacy workflows.
- No live banking, credit, shipping, KYB, payment, email/SMS provider, or AI vendor has been activated.
- A successful source-test suite does **not** certify production security. Formal sign-off requires recorded evidence, reviewer identity, dates and staging/production logs.

## Acceptance gate
Stop a production launch if any critical item above is incomplete. Keep public money movement, supplier order execution and credit decisions disabled until approved.

## Retention cleanup
The trusted worker entrypoint `python -m app.maintenance` removes expired sessions, authentication-attempt metadata older than two days, and read notifications older than the configured period (default 90 days). Schedule only after a documented retention policy, and send counts to the monitoring system. It does not purge audit or trade transaction records without approved retention rules.
