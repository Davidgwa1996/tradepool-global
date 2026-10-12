# TradePool Global — Final Go-Live and GitHub Release Procedure

**Dated:** 12 October 2026. **Current confirmed state:** GitHub repo `Davidgwa1996/tradepool-global` is linked to Railway project `mellow-transformation`, environment `production`; FastAPI and Postgres Online, frontend listed `Sleeping`; historical browser `/api/health/full` confirmed frontend ready, backend ready and database reachable. `financial_integrations=disabled`. Railway CLI lists `https://tradepoolglobal.com`; its public DNS/TLS/availability have not been independently verified here.

This checklist addresses the *existing deployed source*. The attached documentation-only patch does **not** implement email/KYB, model-backed AI, actual purchase funding, payments, customs or shipment tracking. Do not label those as ready.

## A. Fix front-end sleeping and validate the domain

1. Railway dashboard → `mellow-transformation` → `production` → `frontend` → **Settings → Deploy → Serverless**.
2. If **Enable Serverless** is On, turn it Off for the main public website. Apply changes and **redeploy** for the change to affect a fresh container. The site may cost more while idle; set billing alerts. If already Off, inspect deployment health and workspace usage limits instead of changing the database.
3. VS Code PowerShell in the existing project root (already logged into Railway):

```powershell
railway status
railway domain list --service frontend --environment production
railway domain status tradepoolglobal.com
```

4. Open `https://tradepoolglobal.com` in an incognito browser window and on a phone. Check HTTPS padlock and homepage; do not assume the command-line URL implies a working DNS configuration.
5. Test the site from Windows:

```powershell
Resolve-DnsName tradepoolglobal.com
try { Invoke-RestMethod -Uri 'https://tradepoolglobal.com/api/health/full' -TimeoutSec 35 | ConvertTo-Json } catch { Write-Warning $_.Exception.Message }
py -3.12 .\scripts\verify_public_release.py --base-url https://tradepoolglobal.com
```

6. The acceptance response must report `frontend=ready`, `backend=ready`, `database=reachable`. `financial_integrations=disabled` is expected.
7. Once the branded domain is demonstrably operational, ensure the **frontend** `APP_ALLOWED_ORIGINS` and applicable backend `CORS_ORIGINS` include `https://tradepoolglobal.com`. Update approved redirect URLs for any external sign-in or email providers. Preserve the working `API_BASE_URL` and production `DATABASE_URL`; changing them is unnecessary for a domain rename.
8. Only then share the branded link with investors. If DNS fails, follow `docs/RAILWAY_DOMAIN_AND_OPERATIONS.md`; do not delete working domain entries blindly.

## B. Install reviewed investor/readme update locally (documentation only)

1. Download `TradePool_Production_Release_Docs_Update.zip` and `Install-TradePool-Final-Docs.ps1` into Downloads.
2. Run the installer from PowerShell while in `C:\Users\njaud\KCB_TradePool_Investor_Complete`. It verifies hashes and makes backups of replaced documentation. It does not edit application runtime source, secrets, migrations or customer data.
3. Open `README.md` and `docs/INVESTOR_BRIEF.md`. Check all commercial and project-status claims. The source snapshot is for review only; never overwrite the current deployed repository with an older ZIP.

## C. Local verification before a GitHub commit

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
railway status
# Review branch and tracked changes before staging anything
 git status --short
 git branch --show-current
 git remote -v
# Backend tests
Set-Location .\backend
..\.venv\Scripts\python.exe -m pytest -q tests
Set-Location ..
# Frontend quality
Set-Location .\frontend
npm.cmd ci
npm.cmd run typecheck
npm.cmd run build
Set-Location ..
# Documentation read-only checker unit tests
.\.venv\Scripts\python.exe -m pytest -q .\scripts\test_verify_public_release.py
# Public health (does not create or change records)
py -3.12 .\scripts\verify_public_release.py --base-url https://tradepoolglobal.com
```

If `npm ci` fails because no `package-lock.json` is in `frontend`, use `npm.cmd install`, check the lockfile, and rerun builds. Do not commit secrets or generated artifacts.

## D. Safe GitHub commit and deployment

1. Prefer a **feature branch** and pull request. Check existing branch first: `git branch --show-current`.
2. To create a fresh docs branch while on `main`:

```powershell
 git switch -c docs/investor-release-20261012
 git add README.md docs/INVESTOR_BRIEF.md docs/PHASE_A_TO_E_IMPLEMENTATION.md docs/AI_INTELLIGENCE_ARCHITECTURE.md docs/RAILWAY_DOMAIN_AND_OPERATIONS.md docs/RELEASE_ACCEPTANCE_MATRIX.md docs/FINAL_DOCUMENTATION_RELEASE.md docs/FINAL_GO_LIVE_AND_GITHUB_RELEASE.md scripts/verify_public_release.py scripts/test_verify_public_release.py
 git diff --cached --name-only
 git diff --cached --check
 git commit -m "Update investor README and production release checklist"
 git push -u origin docs/investor-release-20261012
```

If the branch exists, use a different descriptive name. Check staged files for passwords, `.env` files, dumps and customer exports **before committing**. If there are actual code edits, run tests and add the intended code paths individually. Never use `git add -f .env`.

3. GitHub → private repo `Davidgwa1996/tradepool-global` → **Compare & pull request**. Review diff and CI, then merge into the branch configured for Railway production deployment. Confirm Railway service root directories: `/frontend` and `/backend`.
4. Documentation-only changes do not need a fresh DB migration; Railway may still rebuild a service after a merge. Observe new deployment status and do not use `railway up` from the monorepo root when GitHub auto-deploy is already configured. `railway up` deploys local files and can cause a separate deployment unrelated to the GitHub commit.
5. Verify commit SHA in GitHub vs Railway; verify public domain and `/api/health/full` after deployment; inspect logs for errors; monitor first 30–60 minutes; ensure rollback target is known.

## E. Backups, alerts and operational controls

1. Railway → **Postgres → Backups**; schedule backups and document retention/cost. Independently rehearse `pg_dump`/`pg_restore` into a **separate** database. Never overwrite production as a test.
2. Railway → **Observability**: frontend/back CPU/memory, restart/error logs, Postgres resources; configure webhook/notifications and **independent** uptime checks for `https://tradepoolglobal.com/api/health/full`.
3. Maintain incident severity, accountable on-call contact and deployment rollback procedure. Test alert delivery and save proof.
4. Protect first-owner role with MFA, formal email verification and audited administrative access before opening unrestricted registration. Disable real payments until licensed partners and reconciliation controls are approved.
5. Complete all A–E gates in `docs/PHASE_A_TO_E_IMPLEMENTATION.md` and the objective evidence register `docs/RELEASE_ACCEPTANCE_MATRIX.md`. AI recommendation quality, funding approvals and verified fulfilment are not a switch in Railway; they are separate engineering and partner projects.

## Investor release position

Once DNS and visual QA pass, use **`https://tradepoolglobal.com`** as a *working marketplace prototype* investor showcase. Share the README/investor brief with clear `implemented / not yet live` distinctions. Do not claim end-to-end shipment, verified suppliers, lender funding or AI production matching until objective evidence exists.

### Official references

- https://docs.railway.com/deployments/serverless
- https://docs.railway.com/guides/cut-idle-costs-serverless
- https://docs.railway.com/cli/domain
- https://docs.railway.com/cli/deploying
