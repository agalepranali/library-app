~# run_app.ps1
# Script to activate the virtual environment, apply migrations and start the Django development server.
# Run this from the workspace root (it should be the folder containing 'abhyas_academy').
# Requires: Python 3.12+ with Django 5.0 and dependencies installed in .venv

# ensure script runs from its own directory
$base = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $base

# ---- locate the virtual environment (search current folder, then up 2 levels) ----
$venvRoot = $null
foreach ($candidate in @(
    $base,
    (Split-Path -Parent $base),
    (Split-Path -Parent (Split-Path -Parent $base))
)) {
    $testPath = Join-Path $candidate ".venv\Scripts\Activate.ps1"
    if (Test-Path $testPath) {
        $venvRoot = $candidate
        break
    }
}

if ($null -eq $venvRoot) {
    Write-Error "Could not find a .venv folder in '$base' or its parent directories."
    Write-Host "Create one with: python -m venv .venv" -ForegroundColor Yellow
    Write-Host "Then run: .venv\Scripts\pip install -r abhyas_academy\requirements.txt" -ForegroundColor Yellow
    Pop-Location
    exit 1
}

$venvActivate = Join-Path $venvRoot ".venv\Scripts\Activate.ps1"
$venvPip      = Join-Path $venvRoot ".venv\Scripts\pip.exe"
$venvPython   = Join-Path $venvRoot ".venv\Scripts\python.exe"

Write-Host "Found virtual environment at: $venvRoot\.venv" -ForegroundColor Green
Write-Host "Activating virtual environment..." -ForegroundColor Green
& $venvActivate

# change into Django project directory
Set-Location -Path (Join-Path $base "abhyas_academy")

# ensure config exists
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Write-Host "Copying .env.example to .env..." -ForegroundColor Cyan
        Copy-Item ".env.example" ".env"
    }
    else {
        Write-Host "Creating default .env file..." -ForegroundColor Cyan
        Set-Content ".env" "DEBUG=True`nSECRET_KEY=django-insecure-dev-key`n"
    }
}

# upgrade pip + setuptools so pkg_resources and wheel are available
Write-Host "Upgrading pip and setuptools..." -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip setuptools wheel | Out-Null

# install / update dependencies (use python -m pip to bypass broken pip.exe launcher)
Write-Host "Installing dependencies..." -ForegroundColor Cyan
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to install dependencies."
    Pop-Location
    exit 1
}

# make migrations
Write-Host "Generating migrations for all apps..." -ForegroundColor Cyan
& $venvPython manage.py makemigrations
if ($LASTEXITCODE -ne 0) {
    Write-Error "makemigrations failed. Check the error above."
    Pop-Location
    exit 1
}

# run migrations (safe to run every time)
Write-Host "Applying migrations..." -ForegroundColor Cyan
& $venvPython manage.py migrate
if ($LASTEXITCODE -ne 0) {
    Write-Error "Migration failed. Check the error above."
    Pop-Location
    exit 1
}

# start frontend server
Write-Host "[OK] Database and Backend Config ready" -ForegroundColor Green
Write-Host "Starting frontend server in a new terminal on port 3000..." -ForegroundColor Cyan
$frontendPath = Join-Path $base "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location -Path '$frontendPath'; & '$venvPython' -m http.server 3000"

# start backend configuration
Write-Host "Starting Django backend server..." -ForegroundColor Cyan
Write-Host ""
Write-Host "> Access the Frontend at: http://127.0.0.1:3000/" -ForegroundColor Yellow
Write-Host "> Access the Backend at:  http://127.0.0.1:8000/api/" -ForegroundColor Yellow
Write-Host "> Admin panel:            http://127.0.0.1:8000/admin/" -ForegroundColor Yellow
Write-Host "> Admin Username:         admin" -ForegroundColor Yellow
Write-Host "> Admin Password:         admin@123" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press CTRL-BREAK to stop the backend server" -ForegroundColor Gray

& $venvPython manage.py runserver

# return to original directory when server stops
Write-Host ""
Write-Host "Server stopped." -ForegroundColor Gray
Pop-Location

Write-Host ""

