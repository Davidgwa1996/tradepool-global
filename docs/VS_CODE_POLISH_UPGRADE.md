# TradePool Network — October 2026 VS Code update guide

This update is meant for the **already-running** TradePool installation. It does **not** require reinstalling Docker, extracting a fresh full repository, renaming your VS Code folder or deleting PostgreSQL. It preserves accounts and `.env` by using a reversible, additive database migration. The update does not connect real banking services.

## Files to download (save in Windows Downloads)

1. `TradePool_Polished_InPlace_Patch.zip` — apply to your running project.
2. `Install-TradePool-Polish.ps1` — makes a database/file backup and applies the patch.
3. `Restore-TradePool-Polish.ps1` — **emergency rollback only**, requires explicit acknowledgement because it restores database data to the prepatch point.
4. `TradePool_Polished_Full_Source.zip` — optional full reviewed project source for a future clean setup or GitHub.

## Phase 1: Confirm downloaded files in VS Code PowerShell

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
Test-Path "$env:USERPROFILE\Downloads\TradePool_Polished_InPlace_Patch.zip"
Test-Path "$env:USERPROFILE\Downloads\Install-TradePool-Polish.ps1"
Test-Path .\compose.yaml
docker compose ps
```

All three `Test-Path` commands must return `True`. The DB should be running and healthy. Start Docker Desktop if needed, then use `docker compose up -d db` to start just PostgreSQL.

## Phase 2: Check script and apply in place

```powershell
code "$env:USERPROFILE\Downloads\Install-TradePool-Polish.ps1"
```

Review the script, then in the terminal run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\Install-TradePool-Polish.ps1" -ProjectPath "$env:USERPROFILE\KCB_TradePool_Investor_Complete" -PatchZip "$env:USERPROFILE\Downloads\TradePool_Polished_InPlace_Patch.zip"
```

The installer validates every ZIP file hash, copies a custom-format PostgreSQL `pg_dump` to a timestamped `TradePool_Polish_Update_Backup_*` folder, backs up replaced and deleted source files, applies the patch in the same folder, and runs `docker compose up -d --build backend frontend`. It does **not** delete PostgreSQL volumes or edit `.env`.

**If the script stops with an error:** Do not repeat it blindly. Retain the backup folder and terminal output and investigate the completed stage first. Never use `docker compose down -v`.

## Phase 3: Confirm startup and migration

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
docker compose ps
docker compose logs --tail=80 backend
Invoke-RestMethod http://localhost:8000/health
docker compose exec -T backend python -m alembic current
```

Migration head should show `cb20261011`. All 3 Docker services (`db`, `backend`, `frontend`) should be running.

## Phase 4: Inspect the website

```powershell
Start-Process 'http://localhost:3000/'
Start-Process 'http://localhost:3000/pools'
Start-Process 'http://localhost:3000/how-it-works/video'
```

Hard refresh with `Ctrl + Shift + R`. Verify:

1. Anyone can see the landing page and **Get started · Browse pools** without an account.
2. Landing page shows original product imagery and two illustrative AI-generated scenes with working people.
3. Reviewed pools are publicly viewable, with application spaces or **Full**. If none are reviewed yet, the page truthfully shows no available pools rather than inventing examples.
4. A visitor may browse a pool detail but **must register or sign in before applying**. Signup/login sends them back to the selected pool.
5. After signing in, eligible open pools take an application budget, subject to a limit; no payment takes place.
6. Creating a new pool stores it privately as `PENDING_REVIEW` rather than automatically making it live.
7. Open `/dashboard` after logging in and confirm saved requests and applications stay private.
8. `/how-it-works/video`: choose **Play with narration**, test a clear installed voice, enable captions and use chapter buttons. The original robotic soundtrack is gone.
9. Press `F12` then `Ctrl + Shift + M` to inspect widths 320, 375, 390, 768 and 1024; check no horizontal scrolling, mobile navigation, large buttons and contrast.

**Important:** Application places indicate whether the platform will accept more *review requests*, not confirmed supplier stock or funded purchasing allocation.

## Phase 5: Verify database data (without showing personal data)

```powershell
docker compose exec -T db psql -U tradepool -d tradepool_demo -c 'SELECT COUNT(*) FROM accounts;'
docker compose exec -T db psql -U tradepool -d tradepool_demo -c 'SELECT COUNT(*) FROM trade_pools;'
docker compose exec -T db psql -U tradepool -d tradepool_demo -c 'SELECT COUNT(*) FROM pool_memberships;'
```

The earlier registered account records must still exist; the schema change adds an `application_limit` column to `trade_pools` with default 20 for previous rows.

## Phase 6: Run source and browser checks

With Python 3.12 installed:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
Set-Location .\backend
..\.venv\Scripts\python.exe -m pytest -q tests
Set-Location ..
```

With Node.js installed (use `npm.cmd` if PowerShell blocks `npm.ps1`):

```powershell
Set-Location .\frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
Set-Location ..
```

To run actual Chromium mobile smoke checks after the Docker site is up:

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe .\scripts\browser_smoke.py
```

Screenshots appear in `artifacts/browser`. Automated checks are **not** a certification of WCAG 2.2 AA. Test actual phones after deploying to a secure test host; the default Compose config intentionally binds port 3000 to loopback rather than your public network.

## Optional: produce an MP4 with embedded voice narration

The built-in visual tour is silent and uses device/browser text-to-speech to avoid the previous robotic recording. Microsoft Edge may offer natural voices. To generate an MP4 you can play **outside** the website, use an installed Windows voice:

```powershell
winget install --id Gyan.FFmpeg -e
ffmpeg -version
py -3.12 --version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File '.\scripts\Build-TradePool-Windows-Narration.ps1' -ProjectPath "$PWD"
docker compose up -d --build frontend
```

It outputs `frontend/public/videos/tradepool-network-voiced-tour.mp4`. The video page detects it and plays its embedded audio by default, with an option to switch back to device voices. The quality depends on the installed voice and is **not guaranteed to be studio-quality**. For a true professional voiceover, record each of the nine chapter scripts as `00.wav` through `08.wav` and run `py -3.12 scripts/mux_voiceover.py --wav-dir <folder-containing-WAVs>` before rebuilding frontend.

## Rollback warning

`Restore-TradePool-Polish.ps1` is for emergencies only. Because this update migrates PostgreSQL, the rollback must restore the database backup **and will discard any records created after the backup**. The script therefore requires `-RestoreDatabase` and an interactive `RESTORE` confirmation. Do not use it unless necessary. Ask for help and share redacted logs first.

## Production-readiness reminder

This application remains a controlled marketplace pilot, not a real any specific bank payment or financing platform. See `docs/RELEASE_READINESS.md` for remaining email verification, fraud controls, supplier KYB, independent security review, permission and audit systems, real stock and capacity management, banking/legal approvals, and partner integrations.
