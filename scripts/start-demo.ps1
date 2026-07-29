param(
  [switch]$UseRealEvaluation
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Logs = Join-Path $Root "logs"
New-Item -ItemType Directory -Force -Path $Logs | Out-Null

function Test-Command($Name) {
  return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Start-DemoProcess($Name, $FilePath, $Arguments, $WorkingDirectory, $ExtraEnv = @{}) {
  $stdout = Join-Path $Logs "$Name.out.log"
  $stderr = Join-Path $Logs "$Name.err.log"
  $argText = ($Arguments | ForEach-Object {
    $value = [string]$_
    if ($value -match '\s') { '"' + ($value -replace '"', '\"') + '"' } else { $value }
  }) -join " "
  $envText = ""
  foreach ($key in $ExtraEnv.Keys) {
    $envText += "set `"$key=$($ExtraEnv[$key])`" && "
  }
  $command = "$envText cd /d `"$WorkingDirectory`" && $FilePath $argText > `"$stdout`" 2> `"$stderr`""
  $process = Start-Process -WindowStyle Hidden -FilePath "cmd.exe" -ArgumentList @("/c", $command) -PassThru
  return [pscustomobject]@{ name = $Name; pid = $process.Id; stdout = $stdout; stderr = $stderr }
}

Write-Host "Checking runtimes..."
Write-Host "Python: $(if (Test-Command python) { (python --version) } else { 'missing' })"
Write-Host "Node: $(if (Test-Command node) { (node --version) } else { 'missing' })"
Write-Host "npm: $(if (Test-Command npm.cmd) { (npm.cmd --version) } else { 'missing or blocked' })"
Write-Host "Java: $(if (Test-Command java) { 'available' } else { 'missing' })"

$pids = @()

$pids += Start-DemoProcess "ai-tutor-service" "python" @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8001") (Join-Path $Root "ai-tutor-service") @{
  "LLM_MODE" = "mock"
}

$evaluationStarted = $false
if ($UseRealEvaluation -and (Test-Command java)) {
  $pids += Start-DemoProcess "evaluation-service" ".\gradlew.bat" @("bootRun") (Join-Path $Root "evaluation-service") @{}
  $evaluationStarted = $true
}

if (-not $evaluationStarted) {
  $pids += Start-DemoProcess "mock-evaluation-service" "python" @("-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8002") (Join-Path $Root "tools\mock-evaluation-service") @{}
}

$pids += Start-DemoProcess "mock-member5-service" "python" @("-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8003") (Join-Path $Root "tools\mock-member5-service") @{}

$pids += Start-DemoProcess "backend" "python" @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8080") $Root @{
  "PYTHONPATH" = "backend"
  "DB_TYPE" = "sqlite"
  "SQLITE_PATH" = "./demo.db"
  "AI_SERVICE_URL" = "http://127.0.0.1:8001"
  "EVALUATION_SERVICE_URL" = "http://127.0.0.1:8002"
  "RECOMMENDATION_SERVICE_URL" = "http://127.0.0.1:8003"
}

$pids += Start-DemoProcess "frontend" "npm.cmd" @("run", "dev", "--", "--host", "127.0.0.1", "--port", "3000") (Join-Path $Root "frontend") @{}

$pids | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $Logs "demo-pids.json") -Encoding UTF8

Write-Host ""
Write-Host "Demo services are starting. Run scripts/check-demo.ps1 after a few seconds."
Write-Host "AI Tutor:          http://127.0.0.1:8001/docs"
Write-Host "Backend:           http://127.0.0.1:8080/api/health"
Write-Host "Evaluation:        http://127.0.0.1:8002/api/evaluations/health"
Write-Host "Member5 Mock:      http://127.0.0.1:8003/api/health"
Write-Host "Frontend:          http://127.0.0.1:3000"
Write-Host "Logs:              $Logs"
Write-Host ""
Write-Host "Note: Mock evaluation/member5 services are for local video recording only."
