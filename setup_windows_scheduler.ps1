# PowerShell Script to Setup Windows Task Scheduler
# Run this as Administrator to create a scheduled task

param(
    [string]$TaskName = "SAM_CSV_Updater",
    [string]$Schedule = "Daily",  # Daily, Weekly, or Custom
    [string]$Time = "02:00"       # Time to run (24-hour format)
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SAM.gov CSV Updater - Task Scheduler Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Get current directory
$ProjectRoot = $PSScriptRoot
$BatchFile = Join-Path $ProjectRoot "schedule_csv_update.bat"

# Check if batch file exists
if (-not (Test-Path $BatchFile)) {
    Write-Host "ERROR: Batch file not found: $BatchFile" -ForegroundColor Red
    Write-Host "Please ensure schedule_csv_update.bat exists in the project root." -ForegroundColor Red
    exit 1
}

Write-Host "Project Root: $ProjectRoot" -ForegroundColor Green
Write-Host "Batch File: $BatchFile" -ForegroundColor Green
Write-Host "Task Name: $TaskName" -ForegroundColor Green
Write-Host "Schedule: $Schedule at $Time" -ForegroundColor Green
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "WARNING: Not running as Administrator" -ForegroundColor Yellow
    Write-Host "The task may not be created with full permissions." -ForegroundColor Yellow
    Write-Host "For best results, run PowerShell as Administrator." -ForegroundColor Yellow
    Write-Host ""
}

# Remove existing task if it exists
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "Removing existing task: $TaskName" -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Create the scheduled task
try {
    Write-Host "Creating scheduled task..." -ForegroundColor Cyan

    # Define the action (what to run)
    $action = New-ScheduledTaskAction -Execute $BatchFile

    # Define the trigger (when to run)
    switch ($Schedule) {
        "Daily" {
            $trigger = New-ScheduledTaskTrigger -Daily -At $Time
            Write-Host "  Schedule: Daily at $Time" -ForegroundColor Gray
        }
        "Weekly" {
            # Run every Monday at specified time
            $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At $Time
            Write-Host "  Schedule: Weekly on Monday at $Time" -ForegroundColor Gray
        }
        "Custom" {
            # Run every 6 hours
            $trigger = New-ScheduledTaskTrigger -Once -At $Time -RepetitionInterval (New-TimeSpan -Hours 6)
            Write-Host "  Schedule: Every 6 hours starting at $Time" -ForegroundColor Gray
        }
        default {
            $trigger = New-ScheduledTaskTrigger -Daily -At $Time
        }
    }

    # Define settings
    $settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -RunOnlyIfNetworkAvailable

    # Register the task
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Description "Automatically downloads latest Contract Opportunities CSV from SAM.gov and updates local file" `
        -RunLevel Limited

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "SUCCESS! Task created successfully" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Task Details:" -ForegroundColor Cyan
    Write-Host "  Name: $TaskName" -ForegroundColor White
    Write-Host "  Schedule: $Schedule at $Time" -ForegroundColor White
    Write-Host "  Script: $BatchFile" -ForegroundColor White
    Write-Host ""
    Write-Host "Management:" -ForegroundColor Cyan
    Write-Host "  View task: Task Scheduler -> Task Scheduler Library" -ForegroundColor White
    Write-Host "  Run now: Get-ScheduledTask -TaskName '$TaskName' | Start-ScheduledTask" -ForegroundColor White
    Write-Host "  Disable: Disable-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host "  Remove: Unregister-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host ""

} catch {
    Write-Host ""
    Write-Host "ERROR: Failed to create scheduled task" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

# Offer to run the task now
Write-Host "Would you like to run the task now to test it? (Y/N): " -NoNewline -ForegroundColor Yellow
$response = Read-Host

if ($response -eq "Y" -or $response -eq "y") {
    Write-Host "Running task now..." -ForegroundColor Cyan
    Start-ScheduledTask -TaskName $TaskName
    Write-Host "Task started. Check csv_updater.log for progress." -ForegroundColor Green
}

Write-Host ""
Write-Host "Setup complete!" -ForegroundColor Green
