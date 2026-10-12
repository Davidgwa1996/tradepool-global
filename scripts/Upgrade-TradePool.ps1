<#
TradePool controlled Windows upgrade script.
Inspect this file before running. It backs up PostgreSQL and old code, then
extracts the approved new ZIP. Does not delete Docker volumes.
Usage:
  .\scripts\Upgrade-TradePool.ps1 -ZipPath 'C:\Users\njaud\Downloads\TradePool_Upgrade.zip'
Run with PowerShell after downloading ZIP; ensure Docker Desktop is started.
#>
param(
 [Parameter(Mandatory=$true)][string]$ZipPath,
 [string]$ProjectPath=(Join-Path $env:USERPROFILE 'KCB_TradePool_Investor_Complete')
)
$ErrorActionPreference='Stop'
if (-not (Test-Path -LiteralPath $ZipPath)) { throw "ZIP not found: $ZipPath" }
if (-not (Test-Path -LiteralPath (Join-Path $ProjectPath 'compose.yaml'))) { throw "Old project root not found: $ProjectPath" }
$parent=Split-Path -Parent $ProjectPath
$projectName=Split-Path -Leaf $ProjectPath
if ($projectName -ne 'KCB_TradePool_Investor_Complete') { throw 'Use the original root project folder name.' }
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss'
$backupPath=Join-Path $parent ($projectName+'_BACKUP_'+$stamp)
$dbBackup=Join-Path $parent ('TradePool_DB_BEFORE_UPGRADE_'+$stamp+'.dump')
Write-Host '1/6: Database backup (custom format)' -ForegroundColor Cyan
Push-Location $ProjectPath
try {
  $dbContainer=(docker compose ps -q db).Trim()
  if (-not $dbContainer) { throw 'Database is not running. Start Docker Compose and retry so the database can be backed up.' }
  docker exec $dbContainer pg_dump -U tradepool -d tradepool_demo -Fc -f '/tmp/tradepool_preupgrade.dump'
  if ($LASTEXITCODE -ne 0) { throw 'pg_dump failed. No project files modified.' }
  docker cp "${dbContainer}:/tmp/tradepool_preupgrade.dump" $dbBackup
  if ($LASTEXITCODE -ne 0 -or -not (Test-Path $dbBackup)) { throw 'Backup copy failed. No project files modified.' }
  Write-Host "Database saved: $dbBackup" -ForegroundColor Green
  Write-Host '2/6: Stop existing services' -ForegroundColor Cyan
  docker compose down
  if ($LASTEXITCODE -ne 0) { throw 'Failed to stop services.' }
} finally { Pop-Location }
Set-Location $parent
Write-Host '3/6: Rename old project folder (keep as backup)' -ForegroundColor Cyan
Rename-Item -LiteralPath $ProjectPath -NewName (Split-Path -Leaf $backupPath)
Write-Host "Source backup: $backupPath" -ForegroundColor Green
Write-Host '4/6: Extract updated project' -ForegroundColor Cyan
try {
  Expand-Archive -LiteralPath $ZipPath -DestinationPath $parent
  if (-not (Test-Path (Join-Path $ProjectPath 'compose.yaml'))) { throw 'ZIP does not contain expected project root.' }
  $oldEnv=Join-Path $backupPath '.env';$newEnv=Join-Path $ProjectPath '.env'
  if (Test-Path $oldEnv) { Copy-Item -LiteralPath $oldEnv -Destination $newEnv }
  else { Copy-Item -LiteralPath (Join-Path $ProjectPath '.env.example') -Destination $newEnv;Write-Warning 'Set LOCAL_DB_PASSWORD in new .env before continuing.' }
} catch { Write-Warning "Extract problem: $_";throw }
Write-Host '5/6: Validate and build' -ForegroundColor Cyan
Push-Location $ProjectPath
try {
  docker compose config --quiet
  if ($LASTEXITCODE -ne 0) { throw 'Docker Compose config failed.' }
  docker compose up -d --build
  if ($LASTEXITCODE -ne 0) { throw 'Build or startup failed. Inspect logs.' }
  Write-Host '6/6: Current service state' -ForegroundColor Cyan
  docker compose ps
} finally { Pop-Location }
Write-Host "Updated project: $ProjectPath" -ForegroundColor Green
Write-Host 'Open this folder in VS Code and browse http://localhost:3000'
Write-Host 'Prior project and pre-upgrade DB dump have been preserved.'
