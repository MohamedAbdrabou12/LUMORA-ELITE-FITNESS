<#
.SYNOPSIS
  Stop the local Lumora services started by scripts/start-local.ps1.
  Stops only the processes it started (by saved PID, including child processes).
  PostgreSQL is left running.
#>
$root = Split-Path -Parent $PSScriptRoot
$runDir = Join-Path $root ".run"

foreach ($name in @("frontend", "backend")) {
    $pidFile = Join-Path $runDir "$name.pid"
    if (-not (Test-Path $pidFile)) { Write-Host "${name}: not running (no pid file)"; continue }
    $procId = [int](Get-Content $pidFile)
    if (Get-Process -Id $procId -ErrorAction SilentlyContinue) {
        # /T stops the whole process tree (cmd -> npx -> node), /F forces it.
        taskkill /PID $procId /T /F | Out-Null
        Write-Host "${name}: stopped (pid $procId)"
    } else {
        Write-Host "${name}: already stopped"
    }
    Remove-Item $pidFile -ErrorAction SilentlyContinue
}
Write-Host "PostgreSQL was left running."
