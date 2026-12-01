# Runs INSIDE a clean Windows container that has no Python. The extracted ZIP is mounted at C:\app.
#   docker run --rm -v "<extracted folder>:C:\app" -v "<repo>\packaging:C:\check" `
#       mcr.microsoft.com/windows/servercore:ltsc2025 powershell -ExecutionPolicy Bypass -File C:\check\clean_windows_test.ps1
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

function Assert([bool]$Condition, [string]$Message) { if (-not $Condition) { throw "FAILED: $Message" } }

foreach ($name in "python", "python3", "py") {
    Assert (-not (Get-Command $name -ErrorAction SilentlyContinue)) "'$name' exists, so this is not a Python-free system"
}
Assert (-not (Test-Path "HKLM:\SOFTWARE\Python")) "Python is registered on this system"
"No Python on this system: $((Get-CimInstance Win32_OperatingSystem).Caption)"

$dir = "C:\Clean Test"
Copy-Item C:\app $dir -Recurse
$server = Start-Process "$dir\PhishingDetector.exe" -ArgumentList "--no-browser" -WorkingDirectory $dir -PassThru `
    -RedirectStandardOutput "$dir\out.txt" -RedirectStandardError "$dir\err.txt"
$base = "http://127.0.0.1:8765"
try {
    $page = $null
    foreach ($attempt in 1..60) {
        try { $page = Invoke-WebRequest "$base/" -UseBasicParsing; break } catch { Start-Sleep 1 }
        Assert (-not $server.HasExited) "the app exited: $(Get-Content "$dir\err.txt" -Raw)"
    }
    Assert ($page -and $page.Content.Contains("<title>Phishing Detector</title>")) "interface did not load"
    foreach ($asset in "styles.css", "app.js") {
        Assert ((Invoke-WebRequest "$base/$asset" -UseBasicParsing).StatusCode -eq 200) "$asset did not load"
    }

    function Check([string]$Label, $Result, [int]$Score, [string]$Classification) {
        Assert ($Result.score -eq $Score -and $Result.classification -eq $Classification) `
            "$Label gave $($Result.score) $($Result.classification)"
        "$Label -> $Score $Classification"
    }
    function Send([string]$Endpoint, [hashtable]$Payload) {
        (Invoke-RestMethod "$base$Endpoint" -Method Post -ContentType "application/json" -Body ($Payload | ConvertTo-Json)).result
    }
    Check "normal URL" (Send "/api/analyze-url" @{url = "https://example.org"}) 0 "NO INDICATORS FOUND"
    Check "suspicious URL" (Send "/api/analyze-url" @{url = "http://192.0.2.10/login"}) 4 "HIGH RISK"
    Check "invalid URL" (Send "/api/analyze-url" @{url = "javascript:alert(1)"}) 0 "INVALID INPUT"
    Check "pasted email" (Send "/api/analyze-email" @{text = "Urgent: enter your password at http://192.0.2.10/login"}) 7 "HIGH RISK"
    foreach ($case in @(@("normal_email.eml", 0, "NO INDICATORS FOUND"), @("suspicious_email.eml", 10, "HIGH RISK"))) {
        $result = (Invoke-RestMethod "$base/api/analyze-email-file" -Method Post -ContentType "application/octet-stream" `
            -InFile "$dir\samples\$($case[0])").result
        Check $case[0] $result $case[1] $case[2]
    }
    "Clean Windows test passed."
}
finally {
    taskkill /T /F /PID $server.Id | Out-Null
}
