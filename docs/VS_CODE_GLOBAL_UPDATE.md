# TradePool Global — updating your existing Windows VS Code project

This is an in-place UI and trade-route update. **Keep your PostgreSQL volume and `.env` file.**

## Install
1. Download `TradePool_Global_InPlace_Patch.zip` and `Install-TradePool-Global.ps1` to `C:\Users\njaud\Downloads`.
2. Open VS Code on the currently running project `C:\Users\njaud\KCB_TradePool_Investor_Complete`.
3. Ensure Docker Desktop is running. Execute `docker compose ps`; PostgreSQL must be healthy.
4. Execute:

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
Test-Path "$env:USERPROFILE\Downloads\TradePool_Global_InPlace_Patch.zip"
Test-Path "$env:USERPROFILE\Downloads\Install-TradePool-Global.ps1"
code "$env:USERPROFILE\Downloads\Install-TradePool-Global.ps1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\Install-TradePool-Global.ps1" -ProjectPath "$env:USERPROFILE\KCB_TradePool_Investor_Complete" -PatchZip "$env:USERPROFILE\Downloads\TradePool_Global_InPlace_Patch.zip"
```

The installer backs up the database and changed files, applies hashed changes, and rebuilds backend/frontend. It does not remove Docker volumes.

## Verify
```powershell
docker compose ps
Invoke-RestMethod "http://localhost:8000/health"
docker compose exec -T backend python -m alembic current
Start-Process "http://localhost:3000"
```

Expected migration: **cb20261011b**. Test `/routes`, `/trade/new?route=Import`, `/trade/new?route=Export`, `/pools/new`, signup and `/catalogue`. Check the animated hero controls on mobile and desktop.

## Code tests
```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete\frontend"
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
Set-Location ..\backend
..\.venv\Scripts\python.exe -m pytest -q tests
```

If `.venv` is absent, follow `README.md` to install Python 3.12 and dependencies. This update does not make banking, KYB, real logistics or live international route availability operational.
