# One-click local demo for Windows: backend (SQLite + real model) + Flutter app in Chrome.
# Run from anywhere:  double-click run_demo.bat  (or: powershell -ExecutionPolicy Bypass -File scripts\run_demo.ps1)
# Needs: Python 3.12+ and Flutter 3.50+ in PATH. First run installs packages (a few minutes).

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
$Mobile = Join-Path $Root "mobile"

function Need($cmd, $hint) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        Write-Host "Не найдено: $cmd. $hint" -ForegroundColor Red
        Read-Host "Нажмите Enter для выхода"
        exit 1
    }
}
Need "python" "Установите Python 3.12+ с python.org (галочка 'Add to PATH')."
Need "flutter" "Установите Flutter: https://docs.flutter.dev/get-started/install/windows"

Write-Host "== 1/4 Python-окружение backend ==" -ForegroundColor Cyan
Set-Location $Backend
if (-not (Test-Path ".venv\Scripts\python.exe")) { python -m venv .venv }
& .venv\Scripts\python.exe -m pip install --disable-pip-version-check -q -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "pip install не удался" }

Write-Host "== 2/4 База данных (SQLite) ==" -ForegroundColor Cyan
$env:DATABASE_URL = "sqlite:///./demo.db"
$env:CORS_ORIGINS = "http://localhost:8080"
if (-not $env:SECRET_KEY) { $env:SECRET_KEY = "local-demo-" + [guid]::NewGuid().ToString("N") }
& .venv\Scripts\alembic.exe upgrade head
if ($LASTEXITCODE -ne 0) { throw "alembic upgrade не удался" }

Write-Host "== 3/4 Запуск сервера в отдельном окне ==" -ForegroundColor Cyan
$serverCmd = "`$env:DATABASE_URL='$($env:DATABASE_URL)'; `$env:CORS_ORIGINS='$($env:CORS_ORIGINS)'; `$env:SECRET_KEY='$($env:SECRET_KEY)'; " +
             "Set-Location '$Backend'; .venv\Scripts\uvicorn.exe app.main:app_factory --factory --host 0.0.0.0 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $serverCmd

$ok = $false
for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 1
    try {
        $h = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 2
        Write-Host ("Сервер работает: inference=" + $h.inference + ", model=" + $h.model_version) -ForegroundColor Green
        $ok = $true; break
    } catch { }
}
if (-not $ok) { Write-Host "Сервер не ответил за 60 с, смотрите второе окно." -ForegroundColor Yellow }

Write-Host "== 4/4 Приложение в Chrome ==" -ForegroundColor Cyan
Write-Host "Swagger UI: http://localhost:8000/docs   Приложение откроется на http://localhost:8080"
Set-Location $Mobile
flutter pub get
flutter run -d chrome --web-port 8080 --dart-define=API_BASE_URL=http://localhost:8000
