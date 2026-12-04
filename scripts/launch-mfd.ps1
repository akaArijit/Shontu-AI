<#
.SYNOPSIS
    Launches MFD Dashboard with proper server management.
    Runs servers hidden/minimized with logs to logs/ folder.
#>

# Configuration
$ProjectRoot = "C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard"
$ApiDir = Join-Path $ProjectRoot "apps\api"
$WebDir = Join-Path $ProjectRoot "apps\web"
$LogsDir = Join-Path $ProjectRoot "logs"
$ApiKey = "mfd_local_dev_key_12345678901234567890123456789012"
$ApiUrl = "http://127.0.0.1:8000"
$FrontendUrl = "http://localhost:3000"
$ApiHealthUrl = "$ApiUrl/api/v1/health"
$FrontendUrl = "http://localhost:3000"

# Ensure logs directory exists
if (-not (Test-Path $LogsDir)) {
    New-Item -ItemType Directory -Path $LogsDir -Force | Out-Null
}

# Log files
$BackendLog = Join-Path $LogsDir "backend-((Get-Date).ToString('yyyyMMdd-HHmmss')).log"
$FrontendLog = Join-Path $LogsDir "frontend-((Get-Date).ToString('yyyyMMdd-HHmmss')).log"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "MFD Dashboard Launcher" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Function to check if a port is in use
function Test-PortInUse {
    param([int]$Port)
    $listeners = [System.Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
    return ($listeners.Port -contains $Port)
}

# Function to wait for HTTP endpoint to be healthy
function Wait-ForHealth {
    param(
        [string]$Url,
        [string]$Name,
        [int]$MaxAttempts = 20,
        [int]$DelaySeconds = 3,
        [hashtable]$Headers = @{}
    )
    
    Write-Host "[INFO] Waiting for $Name to be ready..." -ForegroundColor Yellow
    
    for ($i = 1; $i -le $MaxAttempts; $i++) {
        try {
            $response = Invoke-RestMethod -Uri $Url -Method Get -Headers $Headers -TimeoutSec 5 -ErrorAction Stop
            if ($response) {
                Write-Host "[SUCCESS] $Name is healthy" -ForegroundColor Green
                return $true
            }
        } catch {
            # Ignore errors, retry
        }
        Write-Host "[INFO] Waiting for $Name... (attempt $i/$MaxAttempts)" -ForegroundColor Yellow
        Start-Sleep -Seconds $DelaySeconds
    }
    
    Write-Host "[WARNING] $Name health check timed out after $($MaxAttempts * $DelaySeconds) seconds" -ForegroundColor Red
    return $false
}

# Check and start backend
Write-Host "[INFO] Checking backend API on port 8000..." -ForegroundColor Cyan
if (Test-PortInUse -Port 8000) {
    Write-Host "[INFO] Backend already running on port 8000" -ForegroundColor Green
} else {
    Write-Host "[INFO] Starting backend API on port 8000..." -ForegroundColor Yellow
    # Start backend with output redirected to log file
    $backendProcess = Start-Process -FilePath "cmd.exe" -ArgumentList "/c", "cd /d `"$ApiDir`" && set PYTHONPATH=`$ApiDir` && python -m uvicorn src.mfd_dashboard.main:app --host 0.0.0.0 --port 8000" -PassThru -WindowStyle Hidden -RedirectStandardOutput $BackendLog
    Write-Host "[INFO] Backend process started (PID: $($backendProcess.Id)), logging to: $BackendLog" -ForegroundColor Green
}

# Check and start frontend
Write-Host "[INFO] Checking frontend on port 3000..." -ForegroundColor Cyan
if (Test-PortInUse -Port 3000) {
    Write-Host "[INFO] Frontend already running on port 3000" -ForegroundColor Green
} else {
    Write-Host "[INFO] Starting frontend dev server on port 3000..." -ForegroundColor Yellow
    $env:NEXT_PUBLIC_API_KEY = "mfd_local_dev_key_12345678901234567890123456789012"
    # Start frontend with output redirected to log file
    $frontendProcess = Start-Process -FilePath "cmd.exe" -ArgumentList "/c", "cd /d `"$WebDir`" && npm run dev" -PassThru -WindowStyle Hidden -RedirectStandardOutput $FrontendLog
    Write-Host "[INFO] Frontend process started (PID: $($frontendProcess.Id)), logging to: $FrontendLog" -ForegroundColor Green
}

# Wait for backend health
$backendHealthy = Wait-ForHealth -Url "$ApiHealthUrl" -Name "Backend API" -MaxAttempts 20 -DelaySeconds 3 -Headers @{"X-API-Key" = "mfd_local_dev_key_12345678901234567890123456789012"}

# Wait for frontend
$frontendHealthy = Wait-ForHealth -Url "http://localhost:3000" -Name "Frontend" -MaxAttempts 20 -DelaySeconds 3

# Open browser if both are healthy
if ($backendHealthy -and $frontendHealthy) {
    Write-Host ""
    Write-Host "[SUCCESS] MFD Dashboard is running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Backend API:  http://127.0.0.1:8000" -ForegroundColor Cyan
    Write-Host "Frontend:     http://localhost:3000" -ForegroundColor Cyan
    Write-Host "API Docs:     http://127.0.0.1:8000/docs" -ForegroundColor Cyan
    Write-Host ""
    
    Write-Host "Opening dashboard in browser..." -ForegroundColor Green
    Start-Process "http://localhost:3000"
} else {
    Write-Host "[ERROR] Failed to start one or both services" -ForegroundColor Red
    Write-Host "Check logs in: $LogsDir" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}