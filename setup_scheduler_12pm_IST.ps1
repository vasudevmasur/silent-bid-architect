# PowerShell Script to Setup Windows Task Scheduler for 12pm IST
# IST = UTC+5:30, so 12:00 PM IST = 6:30 AM UTC

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SAM.gov CSV Updater - 12pm IST Schedule" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Calculate local time equivalent of 12pm IST
$ISTTime = Get-Date -Hour 12 -Minute 0 -Second 0
$ISTOffset = [TimeSpan]::FromHours(5.5)
$UTCTime = $ISTTime.AddHours(-5.5)

# Get local timezone offset
$LocalOffset = (Get-TimeZone).BaseUtcOffset
$LocalTime = $UTCTime.Add($LocalOffset)

Write-Host "Time Zone Conversion:" -ForegroundColor Yellow
Write-Host "  Target: 12:00 PM IST (India Standard Time)" -ForegroundColor White
Write-Host "  UTC Equivalent: $($UTCTime.ToString('HH:mm'))" -ForegroundColor White
Write-Host "  Your Local Time: $($LocalTime.ToString('HH:mm')) ($((Get-TimeZone).StandardName))" -ForegroundColor Green
Write-Host ""

$TaskName = "SAM_CSV_Updater_Daily_12PM_IST"
$ProjectRoot = $PSScriptRoot
$BatchFile = Join-Path $ProjectRoot "schedule_csv_update.bat"

# Check if batch file exists
if (-not (Test-Path $BatchFile)) {
    Write-Host "ERROR: Batch file not found: $BatchFile" -ForegroundColor Red
    exit 1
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

    # Action
    $action = New-ScheduledTaskAction -Execute $BatchFile

    # Trigger - Daily at local equivalent of 12pm IST
    $trigger = New-ScheduledTaskTrigger -Daily -At $LocalTime.ToString('HH:mm')

    # Settings
    $settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -RunOnlyIfNetworkAvailable

    # Register
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Description "Downloads SAM.gov CSV daily at 12:00 PM IST (India Standard Time)" `
        -RunLevel Limited

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "SUCCESS! Task created" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Schedule Details:" -ForegroundColor Cyan
    Write-Host "  Task Name: $TaskName" -ForegroundColor White
    Write-Host "  Runs Daily At: $($LocalTime.ToString('hh:mm tt')) (your local time)" -ForegroundColor White
    Write-Host "  Which equals: 12:00 PM IST" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next Steps:" -ForegroundColor Yellow
    Write-Host "  1. View in Task Scheduler: Win+R -> taskschd.msc" -ForegroundColor White
    Write-Host "  2. Test now: Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host "  3. Check logs: cat csv_updater.log" -ForegroundColor White
    Write-Host ""

} catch {
    Write-Host "ERROR: Failed to create task" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
