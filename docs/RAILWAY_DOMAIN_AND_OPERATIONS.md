# TradePool Global — Rename the Public Website and Operate Railway Safely

**Branded domain shown in Railway CLI (12 Oct 2026):** https://tradepoolglobal.com/ — DNS/HTTPS/public reachability is **not yet independently verified**.  
**Candidate full health endpoint:** https://tradepoolglobal.com/api/health/full (must return HTTP 200 and correct statuses before release).  
**Previously tested Railway-generated URL:** https://frontend-production-6fe0.up.railway.app/ (may remain as fallback if still assigned).  
**Production Railway project:** `mellow-transformation`  
**Actual FastAPI private hostname observed:** `tradepool-global.railway.internal:8000` (may change on a future rename; inspect Railway Networking before updating it).  
**Production backend's old public domain:** temporary testing only; remove after private traffic and callbacks are verified.  
**Current application stage:** backend/DB/frontend health connected, financial integrations disabled.

## 1. Investor-facing domain — two choices

### Preferred: a domain you purchase/control

1. The Railway CLI now **lists** `https://tradepoolglobal.com` on the `frontend` service. First verify whether you control the domain at the registrar, whether the DNS records point to Railway, and whether HTTPS serves the intended site. Do not purchase the name again or delete its DNS records without confirming ownership.
2. Buy the name with a reputable domain registrar. Enable 2FA, domain lock and auto-renewal, using owner-controlled organisation credentials.
3. Railway dashboard → **mellow-transformation** → **production** → **frontend** → **Settings** → **Networking** → **Public Networking** → **+ Custom Domain**.
4. Enter the domain you actually own. For a straightforward launch, use `www.<your-domain>` first; apex/root can also work where DNS supports CNAME flattening/ALIAS.
5. Railway displays a **CNAME or supported routing record and a TXT record**. Copy both record names and values *exactly* from your dashboard, not a generic example.
6. At your registrar's DNS management, add both records; do not reuse unrelated old records or invent an A record for Railway's dynamically addressed edge.
7. Wait for verification and an HTTPS certificate. Open the new domain in private/incognito browser on Wi-Fi and mobile data.
8. In Railway **frontend → Variables**, add the actual `https://...` origin to `APP_ALLOWED_ORIGINS` (for a transition, allow both old and new origins using the app's supported comma-separated format). Update relevant backend `CORS_ORIGINS` values and OAuth/email callback URLs if implemented later.
9. Apply/deploy variables, test login cookie/origin checks and `/api/health/full` on the new domain.
10. Publish one canonical investor URL; redirect old public URLs only after verifying redirects and session behavior. Keep domain renewal/registrar recovery documented.

Railway issues certificates automatically once the domain is properly configured and verified. DNS propagation is variable; don't promise a particular number of minutes.

### Temporary: rename a Railway-provided domain (not needed if the branded domain is working)

Railway currently documents the CLI subcommand:

```powershell
railway domain update frontend-production-6fe0.up.railway.app --domain tradepool-global
```

This is an **illustrative command only** and depends on an authenticated linked Railway CLI, the subdomain label being available and the correct selected project/service/environment. Review `railway domain --help` and confirm the new domain actually resolves *before* updating origins or sharing it. A Railway service can have only one Railway-generated domain, and renaming changes public URLs. A purchased domain is more durable for investors.

### Current frontend Sleeping status

Railway CLI listed `frontend: Sleeping` even though the backend and Postgres were Online. Railway's **Serverless** option (formerly App-Sleeping) is the normal first explanation. Check **Railway → production → frontend → Settings → Deploy → Serverless**. For the primary public site, disable it if always-on response is needed, apply changes and redeploy, and accept possible idle compute charges. Do not edit `DATABASE_URL` or `API_BASE_URL` to treat sleep as a database issue. A service that still sleeps with Serverless disabled requires investigation of usage limits, deployments and Railway support.

Railway's custom domain may be correct even when the service sleeps. Verify with `railway domain list --service frontend --environment production` and `railway domain status tradepoolglobal.com`, then check the browser or run the read-only health checker.

## 2. Railway production settings

| Service | External exposure | Important runtime values |
|---|---|---|
| frontend | Public HTTPS domain | `API_BASE_URL=http://tradepool-global.railway.internal:8000` only while that hostname remains accurate; `TP_COOKIE_SECURE=true`; `APP_ALLOWED_ORIGINS=https://your-actual-domain` |
| Backend | PRIVATE once integration proven | `DATABASE_URL=${{Postgres.DATABASE_URL}}`, `APP_ENV=production`, `PORT=8000`, secret `RATE_LIMIT_PEPPER` |
| Postgres | PRIVATE | Railway-generated credentials, persistent volume, scheduled backup policies |

- Keep backend healthcheck `/health/ready`; frontend readiness endpoint `/api/health/full`.
- Keep production signups/pool publication and CMS flags disabled until approved, since the code does not yet implement identity verification or all relevant safeguards.
- Review Railway **Pre-Deploy Command**: `python -m alembic upgrade head` only if migrations are not already run elsewhere; avoid two conflicting migration runners. Stop and inspect an error rather than repeatedly retrying a destructive migration.
- The existing backend Dockerfile boots FastAPI on `0.0.0.0:${PORT:-8000}`; leave Custom Start Command unset unless deliberately changing that behaviour.
- Railway Config-as-Code is deprecated for newly onboarded services. Configure current Railway source, build, health and migration fields in dashboard or its supported Infrastructure as Code interface; legacy `railway.toml` in the archive is **not** proof of active config.

## 3. After changing the domain — read-only verification

```powershell
# Replace with the ACTUAL verified HTTPS origin, not a speculative domain.
$site = 'https://tradepoolglobal.com'
Invoke-RestMethod "$site/api/health/full"
Invoke-WebRequest "$site/" -Method Get
py -3.12 .\scripts\verify_public_release.py --base-url $site
```

Expected health includes `frontend=ready`, `backend=ready`, `database=reachable`. There may be more keys; `financial_integrations=disabled` must remain honest. This does **not** test login or backup restoration.

## 4. Configure backup and operational monitoring

**Postgres backups:** Railway → production → Postgres → Backups → schedule Daily/Weekly, add independent encrypted logical backups to external object storage, and test a restore in a separate environment. Do not click Restore on production casually.

**Observability:** Railway → production → Observability → widgets for frontend/backend requests/crashes, CPU/RAM/latency/storage. Resource threshold monitors depend on plan. Add independent HTTPS uptime monitor polling the health endpoint with an owner-alert email. The health endpoint is public, so it should remain minimally informative.

**Deploy alerts:** Project Settings → Webhooks; configure a verified authenticated receiver, choose failure/crash events, send a Test Webhook and review delivery. Railway webhook delivery is best-effort, not proof of zero downtime.

**Security monitoring:** Audit owner/admin privilege changes, denied object access, repeated failed logins, unusually rapid pool revisions, upload errors and supplier identity changes. Alerts must not contain account passwords, private document contents, full access tokens or `DATABASE_URL`.

## 5. GitHub release to production

1. Commit on a feature branch, open PR to private repo `Davidgwa1996/tradepool-global`.
2. Require Python tests, Next.js `typecheck` and production build, three-browser QA, security scans and an approved schema migration.
3. Record the deployed commit SHA and a rollback release.
4. Deploy first to a separate Railway staging environment/DB with test data.
5. Pass full health, signup/auth tests, pool authorization and isolated restore.
6. Merge approved branch and deploy production; re-run health, mobile, DNS, support and monitoring smoke tests.
7. Observe first 30–60 minutes actively with an on-call contact and rollback criteria.

## 6. Critical warnings

- Railway project `reliable-surprise/staging` from earlier setup is separate from `mellow-transformation/production` and must not be mistaken for the production database.
- The API public test domain can be removed **after** verifying all internal traffic and any required callback routes. If an external partner needs callbacks, use an authenticated, least-privilege ingress pattern instead of exposing the entire administrative API.
- Do not enable live settlement, financing, purported verified supplier availability or paid-pool commitments from this release alone.
- No custom domain or payment partner has been automatically purchased, configured or approved by these documents.

Official references: https://docs.railway.com/networking/domains/working-with-domains ; https://docs.railway.com/cli/domain ; https://docs.railway.com/networking/private-networking ; https://docs.railway.com/observability ; https://docs.railway.com/volumes/backups
