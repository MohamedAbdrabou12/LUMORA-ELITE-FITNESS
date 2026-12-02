<#
.SYNOPSIS
  Start the Lumora website locally (FastAPI backend + React frontend) against the local
  PostgreSQL database. Never prints credentials.

.EXAMPLE
  pwsh -File scripts/start-local.ps1
  Then open http://localhost:5173

  Stop with:  pwsh -File scripts/stop-local.ps1
#>
param(
    [int]$ApiPort = 8000,
    [int]$WebPort = 5173,
    [string]$PgService = "postgresql-x64-17",
    [switch]$SkipMigrations
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$runDir = Join-Path $root ".run"
$logDir = Join-Path $root "logs"
New-Item -ItemType Directory -Force $runDir, $logDir | Out-Null
$python = Join-Path $backend ".venv\Scripts\python.exe"

function Step([string]$msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }
function Ok([string]$msg) { Write-Host "    OK  $msg" -ForegroundColor Green }
function Fail([string]$msg) { Write-Host "    FAIL $msg" -ForegroundColor Red; exit 1 }

function Test-PortFree([int]$port) {
    -not (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)
}

function Wait-Http([string]$url, [int]$seconds) {
    $deadline = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $r = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 3
            if ($r.StatusCode -lt 500) { return $r }
        } catch { Start-Sleep -Milliseconds 700 }
    }
    return $null
}

Step "Checking prerequisites"
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Fail "Node.js not found (need 22+)." }
Ok "node $(node --version)"
if (-not (Test-Path $python)) { Fail "Backend venv missing. See LOCAL_DEVELOPMENT.md (py -3.12 -m venv backend\.venv)." }
Ok "python $(& $python -c 'import sys; print(sys.version.split()[0])')"
if (-not (Test-Path (Join-Path $backend ".env"))) { Fail "backend\.env missing. Run scripts\setup-local-db.ps1 first." }
Ok "backend\.env present (values not shown)"
if (-not (Test-Path (Join-Path $frontend "node_modules"))) {
    Step "Installing frontend dependencies (npm 11)"
    Push-Location $frontend; npx -y npm@11 ci --no-fund; Pop-Location
}
Ok "frontend dependencies installed"

$svc = Get-Service $PgService -ErrorAction SilentlyContinue
if (-not $svc) { Fail "PostgreSQL service '$PgService' not found." }
if ($svc.Status -ne "Running") { Fail "PostgreSQL service '$PgService' is $($svc.Status). Start it (Services app) and retry." }
Ok "PostgreSQL service running"

foreach ($p in @($ApiPort, $WebPort)) {
    if (-not (Test-PortFree $p)) { Fail "Port $p is already in use. Run scripts\stop-local.ps1 or free the port." }
}
Ok "ports $ApiPort and $WebPort are free"

Step "Database check (read-only; credentials never printed)"
Push-Location $backend
& $python -m app.cli.db_check
if ($LASTEXITCODE -ne 0) { Pop-Location; Fail "Database check failed." }
if (-not $SkipMigrations) {
    Step "Applying pending migrations (owner role from backend\.env)"
    & (Join-Path $backend ".venv\Scripts\alembic.exe") upgrade head
    if ($LASTEXITCODE -ne 0) { Pop-Location; Fail "Migrations failed. See output above." }
    Ok "database schema is at the latest revision"
}
Pop-Location

Step "Starting backend API on port $ApiPort"
$api = Start-Process -FilePath $python -WorkingDirectory $backend -WindowStyle Hidden -PassThru `
    -ArgumentList @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "$ApiPort") `
    -RedirectStandardOutput (Join-Path $logDir "backend.out.log") -RedirectStandardError (Join-Path $logDir "backend.log")
Set-Content (Join-Path $runDir "backend.pid") $api.Id
if (-not (Wait-Http "http://127.0.0.1:$ApiPort/api/v1/health/ready" 40)) { Fail "API did not become ready. See logs\backend.log." }
Ok "API ready (database connected)"

Step "Starting website on port $WebPort"
$web = Start-Process -FilePath "cmd.exe" -WorkingDirectory $frontend -WindowStyle Hidden -PassThru `
    -ArgumentList @("/c", "npx react-router dev --port $WebPort --strictPort") `
    -RedirectStandardOutput (Join-Path $logDir "frontend.log") -RedirectStandardError (Join-Path $logDir "frontend.err.log")
Set-Content (Join-Path $runDir "frontend.pid") $web.Id
if (-not (Wait-Http "http://localhost:$WebPort/" 90)) { Fail "Website did not start. See logs\frontend.log." }
$proxy = Wait-Http "http://localhost:$WebPort/api/v1/packages" 20
if (-not $proxy) { Fail "Website is up but cannot reach the API through the dev proxy." }
Ok "website up; website -> API -> database verified"

Write-Host ""
Write-Host "Lumora is running locally:" -ForegroundColor Green
Write-Host "  Website   http://localhost:$WebPort"
Write-Host "  API       http://127.0.0.1:$ApiPort/api/v1"
Write-Host "  API docs  http://127.0.0.1:$ApiPort/api/v1/docs"
Write-Host "  Logs      $logDir"
Write-Host "Stop with:  pwsh -File scripts\stop-local.ps1"
