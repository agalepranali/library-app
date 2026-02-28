# run_app.ps1
# Script to activate the virtual environment, apply migrations and start the Django development server.
# Run this from the workspace root (it should be the folder containing 'abhyas_academy').
# Requires: Python 3.12+ with Django 5.0 and dependencies installed in .venv

# ensure script runs from its own directory
$base = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $base

# activate the virtual environment
$venvActivate = Join-Path $base ".venv\Scripts\Activate.ps1"
if (Test-Path $venvActivate) {
    Write-Host "Activating virtual environment..." -ForegroundColor Green
    & $venvActivate
} else {
    Write-Error "Virtual environment not found at $venvActivate."
    Write-Host "Create one with: python -m venv .venv"
    Write-Host "Then install dependencies: pip install -r abhyas_academy/requirements.txt"
    Pop-Location
    exit 1
}

# change into Django project directory
Set-Location -Path (Join-Path $base "abhyas_academy")

# run migrations (safe to run every time)
Write-Host "Applying migrations..." -ForegroundColor Cyan
python manage.py migrate
if ($LASTEXITCODE -ne 0) {
    Write-Error "Migration failed. Check the error above."
    Pop-Location
    exit 1
}

# start frontend server
Write-Host "[OK] Database ready" -ForegroundColor Green
Write-Host "Starting frontend server in a new terminal on port 3000..." -ForegroundColor Cyan
$frontendPath = Join-Path $base "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location -Path '$frontendPath'; python -m http.server 3000"

# start backend configuration
Write-Host "Starting Django backend server..." -ForegroundColor Cyan
Write-Host ""
Write-Host "> Access the Frontend at: http://127.0.0.1:3000/" -ForegroundColor Yellow
Write-Host "> Access the Backend at:  http://127.0.0.1:8000/api/" -ForegroundColor Yellow
Write-Host "> Admin panel:            http://127.0.0.1:8000/admin/" -ForegroundColor Yellow
Write-Host "> Admin Username:         admin" -ForegroundColor Yellow
Write-Host "> Admin Password:         admin@123" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press CTRL-BREAK to stop the backend server" -ForegroundColor Gray+ 
Write-Host ""

python manage.py runserver

# return to original directory when server stops
Write-Host ""
Write-Host "Server stopped." -ForegroundColor Gray
Pop-Location
