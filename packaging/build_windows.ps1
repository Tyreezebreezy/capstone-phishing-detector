# Builds PhishingDetector.exe and the class download ZIP. Run on Windows:
#   powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
param([string]$Version = "1.0.0")

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

function Assert-Success([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE)" }
}

$python = ".venv-build\Scripts\python.exe"
if (-not (Test-Path $python)) { py -3 -m venv .venv-build; Assert-Success "venv" }
& $python -m pip install --quiet -r packaging\requirements-build.txt; Assert-Success "pip install"
& $python -m unittest discover; Assert-Success "tests"

& $python -m PyInstaller --noconfirm --clean --onefile --console --log-level WARN `
    --name PhishingDetector --add-data "$PWD\web:web" `
    --distpath dist --workpath build --specpath build launch.py
Assert-Success "PyInstaller"

& $python packaging\smoke_test.py dist\PhishingDetector.exe; Assert-Success "smoke test"

$stage = "release\PhishingDetector-Windows"
$zip = "release\PhishingDetector-Windows-v$Version.zip"
foreach ($old in $stage, $zip) { if (Test-Path $old) { Remove-Item $old -Recurse -Force } }
New-Item -ItemType Directory $stage | Out-Null
Copy-Item dist\PhishingDetector.exe, packaging\README_FIRST.txt $stage
Copy-Item samples $stage -Recurse
Copy-Item LICENSE "$stage\LICENSE.txt"
$pythonHome = & $python -c "import sys; print(sys.base_prefix)"
Copy-Item (Join-Path $pythonHome "LICENSE.txt") "$stage\PYTHON_LICENSE.txt"
$hash = (Get-FileHash "$stage\PhishingDetector.exe" -Algorithm SHA256).Hash.ToLower()
Set-Content "$stage\SHA256SUMS.txt" "$hash  PhishingDetector.exe" -Encoding ascii

# Compress-Archive in Windows PowerShell 5.1 writes backslashes into ZIP entry names.
& $python -c "import shutil, sys; shutil.make_archive(sys.argv[1], 'zip', 'release', 'PhishingDetector-Windows')" "release/PhishingDetector-Windows-v$Version"; Assert-Success "zip"
# Test what classmates actually run: the ZIP, extracted into a path with spaces.
$extracted = "build\extracted zip test"
if (Test-Path $extracted) { Remove-Item $extracted -Recurse -Force }
Expand-Archive $zip $extracted
& $python packaging\smoke_test.py "$extracted\PhishingDetector-Windows\PhishingDetector.exe"; Assert-Success "extracted ZIP smoke test"

"EXE SHA256: $hash"
"ZIP SHA256: " + (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
"ZIP: $zip"
