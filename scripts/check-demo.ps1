$ErrorActionPreference = "Continue"

function Check-Url($Name, $Url) {
  try {
    $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
    [pscustomobject]@{ service = $Name; url = $Url; status = $response.StatusCode; ok = $response.StatusCode -eq 200 }
  } catch {
    [pscustomobject]@{ service = $Name; url = $Url; status = "FAILED"; ok = $false }
  }
}

$checks = @(
  (Check-Url "AI Tutor Health" "http://127.0.0.1:8001/health"),
  (Check-Url "AI Tutor Docs" "http://127.0.0.1:8001/docs"),
  (Check-Url "Backend Health" "http://127.0.0.1:8080/api/health"),
  (Check-Url "Evaluation Health" "http://127.0.0.1:8002/api/evaluations/health"),
  (Check-Url "Member5 Health" "http://127.0.0.1:8003/api/health"),
  (Check-Url "Frontend" "http://127.0.0.1:3000")
)

$checks | Format-Table -AutoSize

if ($checks.ok -contains $false) {
  exit 1
}
exit 0
