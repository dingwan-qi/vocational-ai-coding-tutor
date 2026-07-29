param(
  [switch]$Restart
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Jdk = "C:\Users\lnovo\.codex\.chatgpt-projects\g-p-6a63325d121881919956b6a2116d9a20\java-runtime\jdk17\jdk-17.0.19+10"
$Gradle = "C:\Users\lnovo\.codex\.chatgpt-projects\g-p-6a63325d121881919956b6a2116d9a20\java-runtime\gradle\gradle-9.3.0"

$AiPort = 8011
$EvaluationPort = 8002
$Member5Port = 8094
$BackendPort = 8090
$FrontendPort = 3000

$RuntimeDir = Join-Path $Root "scripts\.runtime"
New-Item -ItemType Directory -Force -Path $RuntimeDir | Out-Null

function Stop-PortProcess {
  param([int]$Port)

  $listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
  foreach ($listener in $listeners) {
    if ($listener.OwningProcess -and $listener.OwningProcess -ne $PID) {
      $process = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
      if ($process) {
        Write-Host "Stopping port $Port process: $($process.ProcessName) ($($process.Id))"
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
      }
    }
  }
}

function Write-ServiceScript {
  param(
    [string]$FileName,
    [string]$Title,
    [string]$Body
  )

  $path = Join-Path $RuntimeDir $FileName
  $script = @"
`$host.UI.RawUI.WindowTitle = '$Title'
`$ErrorActionPreference = 'Stop'
Write-Host 'Starting: $Title'
try {
$Body
} catch {
  Write-Host ''
  Write-Host 'SERVICE FAILED: $Title'
  Write-Host `$_.Exception.Message
  Write-Host ''
  pause
  exit 1
}
"@
  Set-Content -LiteralPath $path -Value $script -Encoding UTF8
  return $path
}

function Start-ServiceScript {
  param([string]$Path)

  Start-Process -WindowStyle Normal -FilePath "powershell.exe" -ArgumentList @(
    "-NoExit",
    "-NoProfile",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
    $Path
  ) | Out-Null
}

function Test-Http {
  param([string]$Url)

  try {
    Invoke-RestMethod -Uri $Url -TimeoutSec 3 | Out-Null
    return "OK"
  } catch {
    return "WAIT"
  }
}

Write-Host "Project root: $Root"

if (-not (Test-Path -LiteralPath $Jdk)) {
  Write-Host "JDK not found: $Jdk"
  pause
  exit 1
}

if (-not (Test-Path -LiteralPath $Gradle)) {
  Write-Host "Gradle not found: $Gradle"
  pause
  exit 1
}

if ($Restart) {
  Write-Host "Cleaning demo ports..."
  foreach ($port in @($AiPort, $EvaluationPort, $Member5Port, $BackendPort, $FrontendPort)) {
    Stop-PortProcess -Port $port
  }
  Start-Sleep -Seconds 2
}

$aiScript = Write-ServiceScript -FileName "ai-tutor.ps1" -Title "AI Tutor $AiPort" -Body @"
Set-Location -LiteralPath '$Root\ai-tutor-service'
python -m uvicorn app.main:app --host 127.0.0.1 --port $AiPort --reload
"@

$evaluationScript = Write-ServiceScript -FileName "evaluation-java.ps1" -Title "Java Evaluation $EvaluationPort" -Body @"
`$env:JAVA_HOME = '$Jdk'
`$env:Path = '$Jdk\bin;$Gradle\bin;' + `$env:Path
Set-Location -LiteralPath '$Root\evaluation-service'
& '$Gradle\bin\gradle.bat' bootRun --no-daemon
"@

$member5Script = Write-ServiceScript -FileName "member5.ps1" -Title "Member5 $Member5Port" -Body @"
Set-Location -LiteralPath '$Root\tools\mock-member5-service'
python -m uvicorn app_dynamic:app --host 127.0.0.1 --port $Member5Port --reload
"@

$backendScript = Write-ServiceScript -FileName "backend.ps1" -Title "Backend $BackendPort" -Body @"
Set-Location -LiteralPath '$Root'
`$env:PYTHONPATH = 'backend'
`$env:DB_TYPE = 'sqlite'
`$env:SQLITE_PATH = './demo.db'
`$env:AI_SERVICE_URL = 'http://127.0.0.1:$AiPort'
`$env:EVALUATION_SERVICE_URL = 'http://127.0.0.1:$EvaluationPort'
`$env:RECOMMENDATION_SERVICE_URL = 'http://127.0.0.1:$Member5Port'
python -m uvicorn app.main:app --host 127.0.0.1 --port $BackendPort --reload
"@

$frontendScript = Write-ServiceScript -FileName "frontend.ps1" -Title "Frontend $FrontendPort" -Body @"
Set-Location -LiteralPath '$Root\frontend'
`$env:VITE_BACKEND_PROXY_TARGET = 'http://127.0.0.1:$BackendPort'
npm run dev -- --host 127.0.0.1 --port $FrontendPort
"@

Start-ServiceScript -Path $aiScript
Start-Sleep -Seconds 2
Start-ServiceScript -Path $evaluationScript
Start-Sleep -Seconds 2
Start-ServiceScript -Path $member5Script
Start-Sleep -Seconds 2
Start-ServiceScript -Path $backendScript
Start-Sleep -Seconds 2
Start-ServiceScript -Path $frontendScript

Write-Host ""
Write-Host "Services are starting. Wait 20-40 seconds."
Write-Host "Frontend: http://127.0.0.1:$FrontendPort"
Write-Host "Backend docs: http://127.0.0.1:$BackendPort/docs"
Write-Host "AI docs: http://127.0.0.1:$AiPort/docs"
Write-Host "Java evaluation: http://127.0.0.1:$EvaluationPort/api/evaluations/health"
Write-Host "Member5 health: http://127.0.0.1:$Member5Port/api/health"

Start-Sleep -Seconds 25

Write-Host ""
Write-Host "Health check:"
Write-Host "AI:        $(Test-Http "http://127.0.0.1:$AiPort/health")"
Write-Host "Java:      $(Test-Http "http://127.0.0.1:$EvaluationPort/api/evaluations/health")"
Write-Host "Member5:   $(Test-Http "http://127.0.0.1:$Member5Port/api/health")"
Write-Host "Backend:   $(Test-Http "http://127.0.0.1:$BackendPort/api/health")"
Write-Host "Frontend:  $(Test-Http "http://127.0.0.1:$FrontendPort")"

Start-Process "http://127.0.0.1:$FrontendPort"

Write-Host ""
Write-Host "If any item shows WAIT, keep the service windows open and refresh after a few seconds."
Write-Host "To stop the project, close the service windows."
pause
