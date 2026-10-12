# Database backup and restore drill

## Backup before applying any update (VS Code PowerShell)
Run from project root, after checking Docker is running:

```powershell
New-Item -ItemType Directory -Force .\backups | Out-Null
$db = (docker compose ps -q db).Trim()
if (-not $db) { throw 'Database is not running' }
docker exec $db pg_dump -U tradepool -d tradepool_demo -Fc -f /tmp/tradepool_prechange.dump
if ($LASTEXITCODE -ne 0) { throw 'Backup failed' }
docker cp "${db}:/tmp/tradepool_prechange.dump" .\backups\tradepool_prechange.dump
Get-Item .\backups\tradepool_prechange.dump
```

## Isolated restore validation (never overwrite the working application database)

```powershell
$src = (Resolve-Path .\backups\tradepool_prechange.dump).Path
$test = 'tradepool-restore-test'
docker run -d --name $test -e POSTGRES_PASSWORD=temporary-restore-test -e POSTGRES_DB=restore_validation postgres:16-alpine
try {
  Start-Sleep -Seconds 8
  docker cp $src "${test}:/tmp/backup.dump"
  docker exec $test pg_restore -U postgres -d restore_validation --no-owner --no-acl /tmp/backup.dump
  if ($LASTEXITCODE -ne 0) { throw 'Restore drill failed' }
  docker exec $test psql -U postgres -d restore_validation -c 'SELECT COUNT(*) FROM accounts;'
} finally {
  docker rm -f $test
}
```

This test requires local Docker resources. Protect `.dump` files with strict access controls and appropriate encryption, and keep backups outside Git. In Railway, prefer an approved automatic backup policy plus regularly rehearsed restoration to isolated infrastructure. Document the recovery objective and retention period.
