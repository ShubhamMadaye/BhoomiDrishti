# BhoomiDrishti Development Server Startup Script
$RootDir = "c:\Projects\bhmooidristi"
$BackendDir = "$RootDir\backend"
$FrontendDir = "$RootDir\frontend"
$VenvUvicorn = "$RootDir\venv\Scripts\uvicorn.exe"

Write-Host "Starting FastAPI backend on http://localhost:8000 ..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$BackendDir'; & '$VenvUvicorn' app.main:app --host 0.0.0.0 --port 8000 --reload"
Start-Sleep -Seconds 2
Write-Host "Starting Vite frontend on http://localhost:5173 ..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$FrontendDir'; npm run dev"
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Green
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Demo Login:" -ForegroundColor Cyan
Write-Host "  admin@bhoomidrishti.gov.in / BhoomiAdmin@2026"
