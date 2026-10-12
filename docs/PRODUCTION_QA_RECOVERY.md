# TradePool Global — release and recovery validation plan

This plan supplies **executable tests**; it does not claim they have run in your Windows/Railway environment.

## 1. Build the actual Next.js website
```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete\frontend"
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
Set-Location ..
```
If any command fails, the release is **not** ready to deploy. TypeScript syntax-only parsing is not a substitute for a build.

## 2. Complete local browser QA (real browser engines)
Install Python Playwright and browser binaries (can take time):
```powershell
py -3.12 -m pip install playwright
py -3.12 -m playwright install chromium firefox webkit
py -3.12 .\scripts\browser_smoke.py --browsers chromium firefox webkit
```
Screenshots are stored in `artifacts/browser`. Inspect them manually at mobile widths (320 and 390 px), tablet (768 px) and desktop (1440 px). Confirm large images render, controls work, text is readable, no horizontal overflow, and no JS runtime exceptions occur. Use a real iOS/Android device before declaring the mobile experience complete. Keyboard, 200%/400% zoom and screen-reader manual review remain required.

## 3. Backend tests and migrations
```powershell
Push-Location .\backend
py -3.12 -m pytest -q tests
py -3.12 -m alembic current
Pop-Location
```
Only run `alembic` migrations against a database whose backup and schema state you have reviewed.

## 4. Real API ↔ PostgreSQL integration test (opt-in, local only)
With Docker services up, run:
```powershell
py -3.12 .\scripts\test_live_integration.py --allow-local-writes
```
Creates a disposable test account, private pool and request, checks matching and logout, using your **real local PostgreSQL** rather than an in-memory test database. Do not run this on production. It intentionally leaves those test records visible for review.

## 5. Limited local API concurrency/load smoke test
With Docker frontend/backend/database running:
```powershell
py -3.12 .\scripts\load_smoke.py --requests 150 --workers 10
```
The script tests **read-only** APIs and outputs p95, median, error count and throughput. It does not validate write contention, oversubscription or actual payment idempotency. Formal write-concurrency tests need an isolated seeded PostgreSQL staging environment.

## 6. REAL PostgreSQL restore rehearsal (ISOLATED test database)
```powershell
powershell.exe -NoProfile -File .\scripts\Test-TradePool-Recovery.ps1 -ProjectPath $PWD
```
Makes a custom-format `pg_dump`, restores to a **new separate temporary database**, verifies row counts for core tables, and then drops only that temporary restored database. Original database and Docker named volume are not overwritten. Dumps contain sensitive data: encrypt, restrict access, and never commit them. Schedule monthly drills and document actual elapsed recovery time. A successful rehearsal checks recovery mechanics, not whole-system disaster recovery.

## 7. Staging failure-recovery test (intentional restart)
```powershell
powershell.exe -NoProfile -File .\scripts\Test-TradePool-FailureRecovery.ps1 -ProjectPath $PWD -IUnderstandThisRestartsBackend
```
**Only in local development/staging**. Restarts the backend, checks its readiness and verifies database health. Not equivalent to multi-zone failover, DB recovery, backups or payment reconciliation.

## 8. Production recovery policy (requires implementation and approval)
- Define business-approved RPO and RTO targets. No unverified target is claimed met.
- Enable encrypted, offsite automated database backups and consider PITR-capable managed PostgreSQL plans; assess host capabilities and pricing.
- Restrict restoration permissions. Restore in an isolated environment and periodically compare both schema and data against a clean baseline.
- Test storage/provider failure, interrupted deployments and partially completed migrations with rollback/roll-forward procedures.
- Monitor HTTP error rates, database connections, migration state, response times, authentication failures and availability.
- Record where responsibility lies for backups, incident response, privacy requests and customer complaints.
- Review sensitive data retention, lawful deletion requests and breach notification requirements before production.

## 9. Staging gate and live release requirements
- Frontend build, backend tests, browser QA, database rehearsal, and load smoke test pass; actual results attached to release record.
- Stage behind a **private staging environment** with staging-only credentials and fictional data, never real customer banking details.
- Validate API URLs/CORS/origins, migrations, cookie security, secret management and TLS in that environment.
- Check browser session renewal, account isolation, pool capacity concurrency, service restarts and record consistency.
- Use an independent security review for auth, admin CMS, uploads, BOLA/IDOR, injection, abuse/rate limits and cookies.
- Real finance, customs, suppliers, loans, insurers, delivery and payment releases remain **outside** this code until separately contracted, approved, integrated and tested.
- Do not claim full WCAG AA, high availability, disaster recovery or banking readiness unless measured and signed off.
