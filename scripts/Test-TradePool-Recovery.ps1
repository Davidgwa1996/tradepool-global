# Isolated PostgreSQL recovery drill; source database and named Docker volume are never changed.
[CmdletBinding()]
param([string]$ProjectPath=(Join-Path $env:USERPROFILE 'KCB_TradePool_Investor_Complete'))
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
Push-Location $ProjectPath
$dbName='tp_restore_'+(Get-Date -Format 'yyyyMMddHHmmss')
$backupFolder=Join-Path $ProjectPath 'backups'
New-Item -ItemType Directory -Force -Path $backupFolder | Out-Null
$dump=Join-Path $backupFolder ($dbName+'.dump')
$container=(& docker compose ps -q db | Out-String).Trim()
if(-not $container){Pop-Location;throw 'Start database first with docker compose up -d db'}
$created=$false
try {
  Write-Host '[1/6] Verify original database is ready'
  & docker exec $container pg_isready -U tradepool -d tradepool_demo
  if($LASTEXITCODE -ne 0){throw 'Database is not ready'}
  Write-Host '[2/6] Save a real PostgreSQL custom-format dump'
  & docker exec $container pg_dump -U tradepool -d tradepool_demo -Fc -f /tmp/tp_restore_test.dump
  if($LASTEXITCODE -ne 0){throw 'pg_dump failed'}
  & docker cp "${container}:/tmp/tp_restore_test.dump" $dump
  if($LASTEXITCODE -ne 0 -or -not (Test-Path $dump)){throw 'Backup copy failed'}
  Write-Host '[3/6] Create a NEW isolated database'
  & docker exec $container createdb -U tradepool $dbName
  if($LASTEXITCODE -ne 0){throw 'Could not create isolated restore DB'}
  $created=$true
  Write-Host '[4/6] Restore into the isolated database, never production DB'
  & docker exec $container pg_restore -U tradepool -d $dbName --no-owner --no-privileges --exit-on-error /tmp/tp_restore_test.dump
  if($LASTEXITCODE -ne 0){throw 'pg_restore failed'}
  Write-Host '[5/6] Compare rows and essential tables'
  foreach($table in @('accounts','categories','products','trade_pools','trade_interests')){
    $sql='SELECT count(*) FROM '+$table+';'
    $original=(& docker exec $container psql -U tradepool -d tradepool_demo -Atc $sql | Out-String).Trim()
    if($LASTEXITCODE -ne 0){throw "Cannot query original $table"}
    $restored=(& docker exec $container psql -U tradepool -d $dbName -Atc $sql | Out-String).Trim()
    if($LASTEXITCODE -ne 0 -or $original -ne $restored){throw "Row count mismatch $table original=$original restored=$restored"}
    Write-Host "$table : $original rows matched"
  }
  Write-Host '[6/6] PASS: restored backup verified against isolated database' -ForegroundColor Green
  Write-Host "Retained backup file (KEEP SECURE, NEVER UPLOAD TO GITHUB): $dump"
} finally {
  if($created){
    & docker exec $container dropdb --if-exists -U tradepool $dbName
    if($LASTEXITCODE -ne 0){Write-Warning "Manual cleanup required for isolated test DB: $dbName"}
  }
  Pop-Location
}
