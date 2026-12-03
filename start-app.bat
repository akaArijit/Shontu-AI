@echo off
REM MFD Dashboard - Start Application
REM Starts both backend API and frontend dev server in separate windows

set PROJECT_ROOT=%~dp0
set API_DIR=%PROJECT_ROOT%apps\api
set WEB_DIR=%PROJECT_ROOT%apps\web

echo ==========================================
echo MFD Dashboard Launcher
echo ==========================================
echo.

REM Check if backend is already running on port 8000
netstat -ano | findstr :8000 >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Backend already running on port 8000
) else (
    echo [INFO] Starting backend API on port 8000...
    start "MFD Dashboard - Backend API" cmd /k "cd /d "%API_DIR%" && set PYTHONPATH=%CD% && python -m uvicorn src.mfd_dashboard.main:app --host 0.0.0.0 --port 8000"
)

REM Check if frontend is already running on port 3000
netstat -ano | findstr :3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Frontend already running on port 3000
) else (
    echo [INFO] Starting frontend dev server on port 3000...
    start "MFD Dashboard - Frontend" cmd /k "cd /d "%WEB_DIR%" && set NEXT_PUBLIC_API_KEY=mfd_local_dev_key_12345678901234567890123456789012 && npm run dev"
)

echo.
echo [INFO] Waiting for servers to start...
timeout /t 5 >nul

REM Verify backend health
echo [INFO] Checking backend health...
for /l %%i in (1,1,10) do (
    curl -s -o nul -w "%%{http_code}" -H "X-API-Key: mfd_local_dev_key_12345678901234567890123456789012" http://127.0.0.1:8000/api/v1/health 2>nul | findstr "200" >nul
    if !errorlevel! equ 0 (
        echo [SUCCESS] Backend API is healthy
        goto :frontend_check
    )
    timeout /t 2 >nul
)
echo [WARNING] Backend health check timed out

:frontend_check
echo [INFO] Checking frontend...
for /l %%i in (1,1,10) do (
    curl -s -o nul -w "%%{http_code}" http://localhost:3000 2>nul | findstr "200" >nul
    if !errorlevel! equ 0 (
        echo [SUCCESS] Frontend is ready
        goto :open_browser
    )
    timeout /t 2 >nul
)
echo [WARNING] Frontend check timed out

:open_browser
echo.
echo [SUCCESS] MFD Dashboard is running!
echo.
echo Backend API:  http://127.0.0.1:8000
echo Frontend:     http://localhost:3000
echo API Docs:     http://127.0.0.1:8000/docs
echo.
echo Press any key to open the dashboard in your browser...
pause >nul
start http://localhost:3000

echo Dashboard opened in browser. Close this window to stop servers.
pause