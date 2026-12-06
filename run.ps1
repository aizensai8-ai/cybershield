# run.ps1 - start CyberShield.  Use:  powershell -ExecutionPolicy Bypass -File .\run.ps1
Set-Location -Path $PSScriptRoot
Write-Host "Folder: $(Get-Location)"

$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "Setting up the Python environment (first time only)..."
    py -m venv .venv
    & $py -m pip install --disable-pip-version-check -r requirements.txt
}

if (-not (Test-Path "models\cybershield_model.joblib")) {
    Write-Host "Training the model (first time only, about 30 seconds)..."
    & $py train.py
}

Write-Host ""
Write-Host "CyberShield is running at  http://127.0.0.1:5000"
Write-Host "Press Ctrl+C in this window to stop it."
Start-Process "http://127.0.0.1:5000"
& $py app.py
