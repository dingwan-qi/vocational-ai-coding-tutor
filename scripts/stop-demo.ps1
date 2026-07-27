$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
$PidFile = Join-Path $Root "logs\demo-pids.json"

if (-not (Test-Path -LiteralPath $PidFile)) {
  Write-Host "No demo PID file found."
  exit 0
}

$items = Get-Content -LiteralPath $PidFile -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($item in $items) {
  try {
    $process = Get-Process -Id $item.pid -ErrorAction Stop
    taskkill.exe /PID $process.Id /T /F | Out-Null
    Write-Host "Stopped $($item.name) pid=$($item.pid)"
  } catch {
    Write-Host "Already stopped or not found: $($item.name) pid=$($item.pid)"
  }
}

Remove-Item -LiteralPath $PidFile -Force

# Some Windows shells may leave child processes after stopping cmd.exe.
# Only check the fixed demo ports used by start-demo.ps1.
foreach ($port in @(8001, 8002, 8003, 8080, 3000)) {
  $lines = netstat -ano | Select-String ":$port"
  foreach ($line in $lines) {
    $parts = ($line -split '\s+') | Where-Object { $_ }
    if ($parts.Count -ge 5 -and $parts[3] -eq "LISTENING") {
      $ownerPid = [int]$parts[-1]
      try {
        Stop-Process -Id $ownerPid -Force
        Write-Host "Stopped listener on port $port pid=$ownerPid"
      } catch {
        Write-Host "Could not stop listener on port $port pid=$ownerPid"
      }
    }
  }
}
