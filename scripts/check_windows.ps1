# Run from project root: powershell -ExecutionPolicy Bypass -File .\scripts\check_windows.ps1
Write-Host 'TradePool environment check (Windows)'
foreach ($name in @('code', 'git', 'node', 'npm', 'python', 'docker')) {
    $command = Get-Command $name -ErrorAction SilentlyContinue
    if ($command) { Write-Host ('[OK]  ' + $name + ' -> ' + $command.Source) -ForegroundColor Green }
    else { Write-Host ('[MISSING] ' + $name + ' (see docs/01_WINDOWS_SETUP.md)') -ForegroundColor Yellow }
}
Write-Host ''
Write-Host 'Use docker compose up --build to start frontend, backend and database.'
Write-Host 'Then visit http://localhost:3000 and http://localhost:8000/docs.'
