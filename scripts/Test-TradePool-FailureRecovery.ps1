# DEV/STAGING ONLY. Intentionally restarts the backend service and verifies it recovers.
[CmdletBinding()]
param(
 [string]$ProjectPath=(Join-Path $env:USERPROFILE 'KCB_TradePool_Investor_Complete'),
 [switch]$IUnderstandThisRestartsBackend
)
if(-not $IUnderstandThisRestartsBackend){throw 'Supply -IUnderstandThisRestartsBackend for this intentional development-service restart'}
$ErrorActionPreference='Stop'
Push-Location $ProjectPath
try {
 $url='http://localhost:8000/health/ready'
 $pre=Invoke-RestMethod $url -TimeoutSec 8
 if(-not $pre.ready){throw 'Backend is not ready before drill'}
 Write-Host 'Restarting backend in the LOCAL Docker Compose environment...'
 & docker compose restart backend
 if($LASTEXITCODE -ne 0){throw 'Docker restart failed'}
 $healthy=$false
 for($i=0;$i -lt 30;$i++){
  Start-Sleep -Seconds 2
  try{ $r=Invoke-RestMethod $url -TimeoutSec 4;if($r.ready){$healthy=$true;break} }catch{}
 }
 if(-not $healthy){throw 'FAIL: backend did not recover within 60 seconds'}
 & docker compose exec -T db pg_isready -U tradepool -d tradepool_demo
 if($LASTEXITCODE -ne 0){throw 'Database health failed after restart'}
 Write-Host 'PASS: backend restarted and database remained ready' -ForegroundColor Green
} finally { Pop-Location }
