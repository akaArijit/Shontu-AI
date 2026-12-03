<#
.SYNOPSIS
    Starts the MFD Dashboard application (backend API + frontend dev server)

.DESCRIPTION
    Starts both backend API (port 8000) and frontend dev server (port 3000)
    in separate visible windows, waits for health checks, and opens the dashboard.

.NOTES
    File: start-app.ps1
    Author: MFD Dashboard Team
#>

param()

# Configuration
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$ApiDir = Join-Path $ProjectRoot "apps\api"
$WebDir = Join-Path $ProjectRoot "apps\web"
$ApiKey = "mfd_local_dev_key_12345678901234567890123456789012"
$ApiUrl = "http://127.0.0.1:8000"
$FrontendUrl = "http://localhost:3000"
$ApiHealthUrl = "$ApiUrl/api/v1/health"
$FrontendUrl = "http://localhost:3000"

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
        [int]$MaxAttempts = 15,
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
    $backendProcess = Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "cd /d `"$ApiDir`" && set PYTHONPATH=`$ApiDir` && python -m uvicorn src.mfd_dashboard.main:app --host 0.0.0.0 --port 8000" -PassThru -WindowStyle Normal
    Write-Host "[INFO] Backend process started (PID: $($backendProcess.Id))" -ForegroundColor Green
}

# Check and start frontend
Write-Host "[INFO] Checking frontend on port 3000..." -ForegroundColor Cyan
if (Test-PortInUse -Port 3000) {
    Write-Host "[INFO] Frontend already running on port 3000" -ForegroundColor Green
} else {
    Write-Host "[INFO] Starting frontend dev server on port 3000..." -ForegroundColor Yellow
    $env:NEXT_PUBLIC_API_KEY = "mfd_local_dev_key_12345678901234567890123456789012"
    $frontendProcess = Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "cd /d `"$WebDir`" && npm run dev" -PassThru -WindowStyle Normal
    Write-Host "[INFO] Frontend process started (PID: $($frontendProcess.Id))" -ForegroundColor Green
}

# Wait for backend health
$backendHealthy = Wait-ForHealth -Url "$ApiHealthUrl" -Name "Backend API" -MaxAttempts 15 -DelaySeconds 3 -Headers @{"X-API-Key" = "mfd_local_dev_key_12345678901234567890123456789012"}

# Wait for frontend
$frontendHealthy = Wait-ForHealth -Url "http://localhost:3000" -Name "Frontend" -MaxAttempts 15 -DelaySeconds 3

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
    
    Write-Host ""
    Write-Host "MFD Dashboard is running. Press Enter to stop servers..." -ForegroundColor Yellow
    Read-Host
    
    # Cleanup
    Write-Host "[INFO] Stopping servers..." -ForegroundColor Yellow
    if ($backendProcess) { Stop-Process -Id $backendProcess.Id -Force -ErrorAction SilentlyContinue }
    if ($frontendProcess) { Stop-Process -Id $frontendProcess.Id -Force -ErrorAction SilentlyContinue }
    Write-Host "[INFO] Servers stopped" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Failed to start one or both services" -ForegroundColor Red
    Read-Host "Press Enter to exit"
}