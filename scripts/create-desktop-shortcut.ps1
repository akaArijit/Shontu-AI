<#
.SYNOPSIS
    Creates desktop shortcuts for MFD Dashboard application.

.DESCRIPTION
    Creates "MFD.lnk" on the user's Desktop and "Stop MFD.lnk" in the project folder.
    The shortcuts launch the MFD Dashboard application with proper server management.

.NOTES
    File: scripts/create-desktop-shortcut.ps1
    Run this script to recreate shortcuts if they are deleted.
#>

# Configuration
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Definition)
$ProjectRoot = $ProjectRoot.TrimEnd('\')

# Resolve the real Desktop path (handles OneDrive redirection)
$DesktopPath = [Environment]::GetFolderPath('Desktop')

# Shortcut names
$MfdShortcutName = "MFD.lnk"
$StopShortcutName = "Stop MFD.lnk"

# Target paths
$MfdShortcutPath = Join-Path $DesktopPath $MfdShortcutName
$StopShortcutPath = Join-Path $ProjectRoot $StopShortcutName

# Icon path
$IconPath = Join-Path $ProjectRoot "assets\mfd.ico"

# Launch script path
$LaunchScriptPath = Join-Path $ProjectRoot "scripts\launch-mfd.ps1"
$StopScriptPath = Join-Path $ProjectRoot "scripts\stop-mfd.ps1"

# Ensure logs directory exists
$LogsDir = Join-Path $ProjectRoot "logs"
if (-not (Test-Path $LogsDir)) {
    New-Item -ItemType Directory -Path $LogsDir -Force | Out-Null
}

# Ensure assets directory exists
$IconDir = Split-Path -Parent $IconPath
if (-not (Test-Path $IconDir)) {
    New-Item -ItemType Directory -Path $IconDir -Force | Out-Null
}

# Create a simple icon if it doesn't exist
if (-not (Test-Path $IconPath)) {
    Add-Type -AssemblyName System.Drawing
    $bmp = New-Object System.Drawing.Bitmap(32, 32)
    $graphics = [System.Drawing.Graphics]::FromImage($bmp)
    $graphics.Clear([System.Drawing.Color]::FromArgb(0x12, 0x10, 0x0E)) # ink-950 background
    
    # Draw "M" in copper
    $font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold)
    $brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(0xCF, 0x84, 0x52)) # copper-400
    $stringFormat = New-Object System.Drawing.StringFormat
    $stringFormat.Alignment = [System.Drawing.StringAlignment]::Center
    $stringFormat.LineAlignment = [System.Drawing.StringAlignment]::Center
    $rect = New-Object System.Drawing.RectangleF(0, 0, 32, 32)
    $graphics.DrawString("M", $font, $brush, $rect, $stringFormat)
    
    $bmp.Save($IconPath, [System.Drawing.Imaging.ImageFormat]::Icon)
    $graphics.Dispose()
    $bmp.Dispose()
    Write-Host "[INFO] Created icon: $IconPath" -ForegroundColor Green
}

# Create the MFD.lnk shortcut on Desktop
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($MfdShortcutPath)
$Shortcut.TargetPath = "powershell.exe"
$Shortcut.Arguments = "-ExecutionPolicy Bypass -NoProfile -WindowStyle Hidden -File `"$LaunchScriptPath`""
$Shortcut.WorkingDirectory = $ProjectRoot
$Shortcut.IconLocation = $IconPath
$Shortcut.Description = "Launch MFD Dashboard"
$Shortcut.Save()
Write-Host "[SUCCESS] Created Desktop shortcut: $MfdShortcutPath" -ForegroundColor Green

# Create the Stop MFD.lnk shortcut in project folder
$StopShortcut = $WshShell.CreateShortcut($StopShortcutPath)
$StopShortcut.TargetPath = "powershell.exe"
$StopShortcut.Arguments = "-ExecutionPolicy Bypass -NoProfile -File `"$StopScriptPath`""
$StopShortcut.WorkingDirectory = $ProjectRoot
$StopShortcut.IconLocation = $IconPath
$StopShortcut.Description = "Stop MFD Dashboard servers"
$StopShortcut.Save()
Write-Host "[SUCCESS] Created Stop shortcut: $StopShortcutPath" -ForegroundColor Green

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Shortcuts created successfully!" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  MFD.lnk         -> $DesktopPath\$MfdShortcutName"
Write-Host "  Stop MFD.lnk    -> $ProjectRoot\$StopShortcutName"
Write-Host ""
Write-Host "Double-click MFD.lnk to launch the app." -ForegroundColor Yellow
Write-Host "Double-click Stop MFD.lnk to stop servers." -ForegroundColor Yellow