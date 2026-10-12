# TradePool Global — Release Acceptance Matrix and Evidence Register

**Dated:** 12 October 2026. This document distinguishes confirmed tests from the acceptance work still required. It must be updated with actual logs/links before any higher-level launch.

## Confirmed by user-provided evidence

| Check | Status | Evidence, scope and limitation |
|---|---|---|
| Railway Next.js public health endpoint | **PASS — basic** | `/api/health/full` returned `frontend=ready` |
| Railway private FastAPI connection | **PASS — basic** | Test from frontend Railway Console returned HTTP 200 from `http://tradepool-global.railway.internal:8000/health/ready` |
| Backend database access | **PASS — connectivity** | Backend health reported `database=reachable`; full frontend health later reported same |
| No live finance/payments declared | **CONFIRMED disabled flag** | Health reports `financial_integrations=disabled` |
| Backend unit tests | **PASS in user's local environment** | 24 pytest tests passed with one deprecation warning; this does not prove production data or security |
| Branded domain listed by Railway | **OBSERVED; public verification pending** | `https://tradepoolglobal.com` appears in `railway status`; check DNS, HTTPS, content, wake-up and authentication before marking live |

## Production requirements still unverified (must be explicitly tested)

| Gate ID | Scenario | Evidence needed | Accepting authority |
|---|---|---|---|
| A-01 | Verified email ownership, expiry/replay and reset | Staging and production smoke tests with provider event IDs | Security + Owner |
| A-02 | Owner/staff MFA and account recovery | Passkey/TOTP test plus recovery drill | Security + Owner |
| A-03 | Member/owner/supplier horizontal and vertical access | OWASP ASVS / IDOR test reports, no cross-tenant private data | Security |
| A-04 | Rate limit, WAF, security logging, secrets | Credential-stuffing/staff action tests; secret scanner CI | Security |
| A-05 | KYB/ID vendor & appeals | Contract, consent, sandbox verification and case review | Legal/Compliance |
| A-06 | Legal/privacy/consent/ODPC assessments | Signed notices, record of processing, DPA/licensing review | Legal/DPO |
| B-01 | Alembic on real staging PostgreSQL | `alembic current` = `heads`, migration and rollback logs | Database Engineer |
| B-02 | Backups and encryption | Dashboard settings and offsite-backup job logs | DBA/Security |
| B-03 | Restore rehearsal | Timed isolated `pg_restore`; validated queries & RTO/RPO | DBA/Owner |
| B-04 | Retention/deletion and exports | Signed retention matrix, DPIA and request audit | Privacy Lead |
| C-01 | All three services after deployment | `/api/health/full` HTTP 200 on new domain | Release Engineer |
| C-02 | Full Next.js production build | `npm run typecheck` and `npm run build` log, pinned lock | Release Engineer |
| C-03 | Browser/mobile accessibility | Chromium/Firefox/WebKit, actual iOS/Android, WCAG test report | Frontend QA |
| C-04 | Concurrency and resilience | Race tests, fault injection, p95/error/throughput acceptance | SRE/QA |
| C-05 | Monitoring/alerts and incident drill | Firing alarm reaches human; incident ticket, runbook and recovery | SRE/Owner |
| C-06 | Content and file upload controls | Permission, scanner, object store and retention tests | Security |
| D-01 | Verified data sources | Supplier and tariff/feed contracts plus source provenance | Trade Operations |
| D-02 | Exact and semantic match quality | Labeled eval set, precision/recall/confusion analysis | AI Lead |
| D-03 | AI safety | Injection tests, grounded source IDs, zero verified fabricated candidate IDs in critical test set | AI + Security |
| D-04 | AI cost/availability controls | Timeout, circuit breaker, outage fallback, rollback | SRE + AI |
| E-01 | Supplier capacity and RFQ | Signed supplier contract, validated MOQ/availability/expiry | Trade Operations |
| E-02 | Landed-cost accuracy & compliance | KRA/KEBS/HS evidence, signed forwarding/clearing quotes | Customs Agent + Legal |
| E-03 | Pool financial commitment validity | DB concurrency-safe allocation, customer accepted terms, refund rules | Trade + Legal |
| E-04 | Licensed provider payment / bank finance | Partner contract/authorisation, signed callbacks, settlement reconciliation, chargeback | Payments/Bank/Legal |
| E-05 | Freight → delivery → claims | Carrier/customs events, consignee POD, escalation & closure evidence | Operations |
| E-06 | Independent full lifecycle pilot | Test order, finance/refund if applicable, shipping, delivery, reconciliation | Owner + Partners |

## Public release tiers

| Tier | What may be described as live | Required minimum |
|---|---|---|
| L0 | Investor-facing cloud prototype | Current connectivity plus verified content/mobile review; disclose limitations |
| L1 | Public informational website | C-01/02/03/05, privacy/legal/site support and B-02/03 |
| L2 | Account and pool marketplace | L1 + Phase A/B/C complete, accurate pool verification/review |
| L3 | AI-enhanced verified sourcing | L2 + Phase D complete and monitored |
| L4 | End-to-end real trade and financial services | L3 + Phase E, written licensed partners and full commercial acceptance |

**Rule:** Do not treat a single HTTP 200 as a pass on an entire phase. Keep written signoff, commit SHA, link to CI artifacts, environment, timestamp and corrective actions for each check.

## Immediate live-system read-only check

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
py -3.12 .\scripts\verify_public_release.py --base-url https://tradepoolglobal.com
```

This checks only the reachable **public homepage and health endpoint**. It never creates data, signs in, sees customers or asserts AI or commercial readiness.

## Change log template

| Date UTC | Git SHA | Railway env | Migration | Change approved by | Verification report | Rollback point |
|---|---|---|---|---|---|---|
| TBD | TBD | production | TBD | TBD | TBD | TBD |
