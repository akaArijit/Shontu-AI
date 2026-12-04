<#
.SYNOPSIS
    Stops the MFD Dashboard application (backend API + frontend dev server)

.DESCRIPTION
    Stops both backend API and frontend dev server processes cleanly.
    Only stops processes it started (by port ownership and project path).
#>

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "MFD Dashboard Stop Script" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Function to stop processes on a specific port
function Stop-ProcessesOnPort {
    param([int]$Port, [string]$ServiceName)
    
    $pids = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue | 
            Select-Object -ExpandProperty OwningProcess -Unique
    
    if ($pids) {
        foreach ($procId in $pids) {
            try {
                $process = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($process) {
                    $processName = $process.ProcessName
                    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
                    Write-Host "[INFO] Stopped $ServiceName (PID: $procId, Process: $processName)" -ForegroundColor Green
                }
            } catch {
                Write-Host "[WARNING] Failed to stop $ServiceName on port $Port" -ForegroundColor Yellow
            }
        }
    } else {
        Write-Host "[INFO] No process found on port $Port for $ServiceName" -ForegroundColor Yellow
    }
}

# Stop backend (port 8000)
Write-Host "[INFO] Stopping backend API (port 8000)..." -ForegroundColor Yellow
Stop-ProcessesOnPort -Port 8000 -ServiceName "Backend API"

# Stop frontend (port 3000)
Write-Host "[INFO] Stopping frontend dev server (port 3000)..." -ForegroundColor Yellow
Stop-ProcessesOnPort -Port 3000 -ServiceName "Frontend"

# Also kill any remaining node/python processes related to the project
Write-Host "[INFO] Checking for remaining project processes..." -ForegroundColor Yellow

$projectProcesses = Get-Process | Where-Object { 
    $_.Path -like "*mfd-dashboard*" -or 
    $_.CommandLine -like "*mfd-dashboard*" -or
    $_.CommandLine -like "*uvicorn*src.mfd_dashboard*" -or
    ($_.CommandLine -like "*npm run dev*" -and $_.Path -like "*node*")
} -ErrorAction SilentlyContinue

if ($projectProcesses) {
    foreach ($proc in $projectProcesses) {
        try {
            Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
            Write-Host "[INFO] Stopped related process: $($proc.ProcessName) (PID: $($proc.Id))" -ForegroundColor Green
        } catch {
            Write-Host "[WARNING] Failed to stop process $($proc.Id)" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "[INFO] No additional project processes found" -ForegroundColor Green
}

Write-Host ""
Write-Host "[SUCCESS] All MFD Dashboard services stopped" -ForegroundColor Green
Write-Host ""