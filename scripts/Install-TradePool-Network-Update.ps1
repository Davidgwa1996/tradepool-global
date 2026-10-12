# TradePool Network October 2026 — safe in-place patch, NOT a folder rename.
# Review this script before executing. Does not alter .env or remove Docker volumes.
[CmdletBinding()]
param(
    [string]$ProjectPath = (Join-Path $env:USERPROFILE 'KCB_TradePool_Investor_Complete'),
    [string]$PatchZip = (Join-Path $env:USERPROFILE 'Downloads\TradePool_Network_InPlace_Update.zip')
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if (-not (Test-Path -LiteralPath $PatchZip -PathType Leaf)) { throw "Patch ZIP not found: $PatchZip" }
$compose = Join-Path $ProjectPath 'compose.yaml'
if (-not (Test-Path -LiteralPath $compose -PathType Leaf)) { throw "Expected project compose.yaml not found: $compose" }
if (-not (Test-Path -LiteralPath (Join-Path $ProjectPath '.env'))) { throw 'Your .env file is missing. Do not continue without reviewing local configuration.' }

$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$backup = Join-Path $env:USERPROFILE "TradePool_Network_Update_Backup_$stamp"
$stage = Join-Path $env:TEMP "TradePool_Network_Update_Stage_$stamp"
New-Item -ItemType Directory -Path $backup -Force | Out-Null
New-Item -ItemType Directory -Path $stage -Force | Out-Null
Write-Host '1/7: Extract patch into temporary staging area' -ForegroundColor Cyan
Expand-Archive -LiteralPath $PatchZip -DestinationPath $stage -Force
$manifestFile = Join-Path $stage 'patch-manifest.json'
if (-not (Test-Path -LiteralPath $manifestFile)) { throw 'Missing patch-manifest.json; project remains unchanged.' }
$manifest = Get-Content -LiteralPath $manifestFile -Raw | ConvertFrom-Json
if ($manifest.release -ne 'tradepool-network-oct11-2026') { throw 'Unexpected patch release; project remains unchanged.' }
$projectFull = [System.IO.Path]::GetFullPath($ProjectPath).TrimEnd('\') + '\'
function SafePath([string]$relative) {
    if ([System.IO.Path]::IsPathRooted($relative) -or $relative -match '(^|[\\/])\.\.([\\/]|$)') { throw "Unsafe patch path: $relative" }
    $resolved = [System.IO.Path]::GetFullPath((Join-Path $ProjectPath $relative))
    if (-not $resolved.StartsWith($projectFull, [System.StringComparison]::OrdinalIgnoreCase)) { throw "Patch outside project: $relative" }
    return $resolved
}
foreach ($entry in $manifest.files) {
    $rel = [string]$entry.path
    $null = SafePath $rel
    $source = Join-Path $stage $rel
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Missing patch file: $rel" }
    $actual = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne ([string]$entry.sha256).ToLowerInvariant()) { throw "Invalid SHA-256 for patch file: $rel" }
}
foreach ($rel in $manifest.removed) { $null = SafePath ([string]$rel) }
Write-Host 'Validated patch entries and file hashes.' -ForegroundColor Green

Write-Host '2/7: Verify current local PostgreSQL container' -ForegroundColor Cyan
$dbid = (& docker compose -f $compose ps -q db | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or -not $dbid) { throw 'PostgreSQL is not running. From the project run: docker compose up -d db, then retry.' }
& docker exec $dbid pg_isready -U tradepool -d tradepool_demo
if ($LASTEXITCODE -ne 0) { throw 'Database not ready: aborting before any source modification.' }

Write-Host '3/7: Create database backup without touching Docker volumes' -ForegroundColor Cyan
& docker exec $dbid pg_dump -U tradepool -d tradepool_demo -Fc -f /tmp/tradepool_network_prepatch.dump
if ($LASTEXITCODE -ne 0) { throw 'pg_dump failed: aborting source modification.' }
$dbBackup = Join-Path $backup 'postgres_before_update.dump'
& docker cp "${dbid}:/tmp/tradepool_network_prepatch.dump" $dbBackup
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $dbBackup)) { throw 'Database backup was not copied: aborting.' }
Write-Host "Database backup: $dbBackup" -ForegroundColor Green

Write-Host '4/7: Save current versions of every affected source file' -ForegroundColor Cyan
$existing = @()
foreach ($entry in $manifest.files) {
    $rel = [string]$entry.path
    $destination = SafePath $rel
    if (Test-Path -LiteralPath $destination -PathType Leaf) {
        $target = Join-Path (Join-Path $backup 'originals') $rel
        New-Item -ItemType Directory -Path (Split-Path $target) -Force | Out-Null
        Copy-Item -LiteralPath $destination -Destination $target -Force
        $existing += $rel
    }
}
foreach ($rel in $manifest.removed) {
    $rel = [string]$rel
    $destination = SafePath $rel
    if ((Test-Path -LiteralPath $destination -PathType Leaf) -and ($existing -notcontains $rel)) {
        $target = Join-Path (Join-Path $backup 'originals') $rel
        New-Item -ItemType Directory -Path (Split-Path $target) -Force | Out-Null
        Copy-Item -LiteralPath $destination -Destination $target -Force
        $existing += $rel
    }
}
@{ release=$manifest.release; files=@($manifest.files | ForEach-Object { [string]$_.path }); removed=@($manifest.removed); existing=$existing } |
    ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $backup 'backup-manifest.json') -Encoding UTF8

Write-Host '5/7: Apply updated source files (the current VS Code folder is not renamed)' -ForegroundColor Cyan
foreach ($entry in $manifest.files) {
    $rel = [string]$entry.path
    $destination = SafePath $rel
    New-Item -ItemType Directory -Path (Split-Path $destination) -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $stage $rel) -Destination $destination -Force
}
foreach ($rel in $manifest.removed) {
    $dest = SafePath ([string]$rel)
    if (Test-Path -LiteralPath $dest -PathType Leaf) { Remove-Item -LiteralPath $dest -Force }
}
Write-Host 'Files applied; .env and PostgreSQL data volume were not modified.' -ForegroundColor Green

Write-Host '6/7: Validate Compose and rebuild backend/frontend' -ForegroundColor Cyan
& docker compose -f $compose config --quiet
if ($LASTEXITCODE -ne 0) { throw "Compose configuration failed. Backups are in $backup" }
& docker compose -f $compose up -d --build backend frontend
if ($LASTEXITCODE -ne 0) { throw "Docker build failed. Do not delete backups. Logs: docker compose logs --tail=100. Backup: $backup" }

Write-Host '7/7: Container status' -ForegroundColor Cyan
& docker compose -f $compose ps
Write-Host "Update applied. Backup directory: $backup" -ForegroundColor Green
Write-Host 'Open http://localhost:3000 and http://localhost:3000/how-it-works/video' -ForegroundColor Green
Write-Host 'For rollback, use Restore-TradePool-Network-Update.ps1 with -BackupDirectory pointing to the backup shown above.' -ForegroundColor Yellow
Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
