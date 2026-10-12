# Restore ONLY source files changed by the network update.
# No automatic database restore: this patch made no schema changes.
[CmdletBinding()]
param(
  [Parameter(Mandatory=$true)][string]$BackupDirectory,
  [string]$ProjectPath = (Join-Path $env:USERPROFILE 'KCB_TradePool_Investor_Complete')
)
$ErrorActionPreference='Stop';Set-StrictMode -Version Latest
$manifestPath=Join-Path $BackupDirectory 'backup-manifest.json'
if(-not(Test-Path -LiteralPath $manifestPath)){throw "Backup manifest missing: $manifestPath"}
$manifest=Get-Content -LiteralPath $manifestPath -Raw|ConvertFrom-Json
if($manifest.release -ne 'tradepool-network-oct11-2026'){throw 'Wrong backup version'}
foreach($rel in $manifest.files){
  $dest=Join-Path $ProjectPath ([string]$rel)
  if($manifest.existing -contains $rel){
    $orig=Join-Path (Join-Path $BackupDirectory 'originals') ([string]$rel)
    if(-not(Test-Path -LiteralPath $orig)){throw "Missing backup of $rel"}
    Copy-Item -LiteralPath $orig -Destination $dest -Force
  }elseif(Test-Path -LiteralPath $dest){Remove-Item -LiteralPath $dest -Force}
}
foreach($rel in $manifest.removed){
  if($manifest.existing -contains $rel){
    $orig=Join-Path (Join-Path $BackupDirectory 'originals') ([string]$rel)
    $dest=Join-Path $ProjectPath ([string]$rel)
    New-Item -ItemType Directory -Path (Split-Path $dest) -Force|Out-Null
    Copy-Item -LiteralPath $orig -Destination $dest -Force
  }
}
$compose=Join-Path $ProjectPath 'compose.yaml'
& docker compose -f $compose up -d --build backend frontend
if($LASTEXITCODE -ne 0){throw 'Restore copied source, but Docker build failed. Check logs.'}
Write-Host 'Previous source restored. Database left unchanged.' -ForegroundColor Green
