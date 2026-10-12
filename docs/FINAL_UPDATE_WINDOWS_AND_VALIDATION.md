# TradePool Global — member, editor, security and operations update

## Download
Download `TradePool_Final_Foundation_InPlace_Patch.zip` and `Install-TradePool-Final-Foundation.ps1` into `C:\Users\njaud\Downloads`. **Use the patch**, not the separate full GitHub ZIP, for your existing running project.

## Install through VS Code PowerShell

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
Test-Path "$env:USERPROFILE\Downloads\TradePool_Final_Foundation_InPlace_Patch.zip"
Test-Path "$env:USERPROFILE\Downloads\Install-TradePool-Final-Foundation.ps1"
docker compose ps
docker compose exec -T db pg_isready -U tradepool -d tradepool_demo
code "$env:USERPROFILE\Downloads\Install-TradePool-Final-Foundation.ps1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\Install-TradePool-Final-Foundation.ps1" -ProjectPath "$env:USERPROFILE\KCB_TradePool_Investor_Complete" -PatchZip "$env:USERPROFILE\Downloads\TradePool_Final_Foundation_InPlace_Patch.zip"
docker compose ps
Invoke-RestMethod http://localhost:8000/health/ready
```

The patch installer will print the database/source backup folder. **Keep it.** No `docker compose down -v` commands are used.

## Browser checks
1. Open `http://localhost:3000/profile` after login, edit business city/name, click Save. Refresh: values must persist. Editing legal business identity should reset verification to UNVERIFIED.
2. Open `/dashboard`, create a **pending** pool, then delete it. It disappears from My Pools; an approved/active pool cannot be self-deleted.
3. From your dashboard, close a pool that has only pending applications. Its applicants should be informed; no funds are involved.
4. Open `/notifications`, check for Profile updated and mark as read.
5. Account closure: create a separate expendable test account; withdraw open applications, open `/profile`, type the password and `CLOSE MY ACCOUNT`. Logout must occur. Login again with the old credentials must fail. Do **not** close your main account just to test.
6. Admin content upload: in the LOCAL test database only, promote a verified test operator account. In PowerShell (replace address; use ONLY with your own local test account):

```powershell
docker compose exec -T db psql -U tradepool -d tradepool_demo -c "UPDATE accounts SET role='admin' WHERE email='your-test-admin@example.test' AND status='ACTIVE';"
```

Sign out/in to refresh your identity, open `/admin`, upload a JPEG/PNG/WebP image less than 1 MiB, enter title/body, publish; check homepage, edit, unpublish and remove. Verify ordinary users cannot publish.
7. Open `/routes` and homepage at widths 320, 375, 390, 768 and 1440 px. Check focus, layout, readable image overlays, animation and reduced motion.

## Automated validation

```powershell
# Check service/database after the install:
docker compose exec -T backend python -m alembic current
# Expected: cb20261011c

# Backend tests in a local Python environment (Python 3.12):
py -3.12 -m pip install -r .\backend\requirements.txt
Push-Location .\backend
py -3.12 -m pytest -q tests
Pop-Location

# Node.js LTS is required outside Docker for explicit frontend checks:
Push-Location .\frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
Pop-Location

# Optional browser test (install python playwright & its browser):
py -3.12 -m pip install playwright
py -3.12 -m playwright install chromium
py -3.12 .\scripts\browser_smoke.py
```

## Release boundaries
This build includes working local profile updates, account closure, in-app notifications, owner-only pending pool deletion, admin media/text publishing, request-rate throttling, audit records and database-ready probes. It **does not** provide verified Kenyan business KYB, production-ready identity assurance, real financing, payment execution, licensed customs handling, real supplier commitments, live delivery events, external email/SMS delivery, full SIEM, legally approved retention, completed vulnerability assessment or a certified Railway staging deployment. Those depend on outside infrastructure, decisions and independent checks. Do not offer financial services to the public until all production gates are approved.
