<#
.SYNOPSIS
    Sets up Windows Task Scheduler for Work Tracker email reminder at 4:30 PM daily.

.DESCRIPTION
    Creates a scheduled task that runs the email_reminder.py script daily at 4:30 PM.
    Skips weekends automatically. Requires Administrator privileges.

.PARAMETER SenderEmail
    Email address to send from (e.g., your@gmail.com)

.PARAMETER SenderPassword
    App password for the sender email (not regular password)

.PARAMETER RecipientEmail
    Email to receive reminders (default: niranjana.k@incture.com)

.PARAMETER SmtpServer
    SMTP server (default: smtp.gmail.com)

.PARAMETER SmtpPort
    SMTP port (default: 587)

.EXAMPLE
    .\setup_reminder.ps1 -SenderEmail "me@gmail.com" -SenderPassword "apppassword123"

.EXAMPLE
    .\setup_reminder.ps1 -SenderEmail "me@company.com" -SenderPassword "pass" -RecipientEmail "team@company.com"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$SenderEmail,

    [Parameter(Mandatory=$true)]
    [string]$SenderPassword,

    [string]$RecipientEmail = "niranjana.k@incture.com",

    [string]$SmtpServer = "smtp.gmail.com",

    [int]$SmtpPort = 587
)

# Check admin
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Error "Please run PowerShell as Administrator"
    exit 1
}

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$scriptPath = Join-Path $projectDir "email_reminder.py"
$pythonExe = "python.exe"

if (-not (Test-Path $scriptPath)) {
    Write-Error "email_reminder.py not found in $projectDir"
    exit 1
}

Write-Host "Setting up Work Tracker Email Reminder..." -ForegroundColor Cyan
Write-Host "Project: $projectDir" -ForegroundColor Gray
Write-Host "Script: $scriptPath" -ForegroundColor Gray
Write-Host "Schedule: Daily at 4:30 PM (skips weekends)" -ForegroundColor Gray
Write-Host ""

# Create scheduled task
$action = New-ScheduledTaskAction -Execute $pythonExe -Argument "`"$scriptPath`""
$trigger = New-ScheduledTaskTrigger -Daily -At "4:30PM"
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopOnIdleEnd -AllowStartIfOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

Register-ScheduledTask -TaskName "WorkTracker_EmailReminder" `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Principal $principal `
    -Force

if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to create scheduled task"
    exit 1
}

Write-Host "Task created successfully!" -ForegroundColor Green

# Set environment variables (system-wide)
[Environment]::SetEnvironmentVariable("SENDER_EMAIL", $SenderEmail, "Machine")
[Environment]::SetEnvironmentVariable("SENDER_PASSWORD", $SenderPassword, "Machine")
[Environment]::SetEnvironmentVariable("SMTP_SERVER", $SmtpServer, "Machine")
[Environment]::SetEnvironmentVariable("SMTP_PORT", $SmtpPort.ToString(), "Machine")
[Environment]::SetEnvironmentVariable("REMINDER_EMAIL", $RecipientEmail, "Machine")

Write-Host "Environment variables set." -ForegroundColor Green
Write-Host ""
Write-Host "Setup complete!" -ForegroundColor Cyan
Write-Host ""
Write-Host "To test now:" -ForegroundColor Yellow
Write-Host "  python email_reminder.py" -ForegroundColor Gray
Write-Host ""
Write-Host "To view task:" -ForegroundColor Yellow
Write-Host "  Task Scheduler -> WorkTracker_EmailReminder" -ForegroundColor Gray
Write-Host ""
Write-Host "To remove:" -ForegroundColor Yellow
Write-Host "  Unregister-ScheduledTask -TaskName 'WorkTracker_EmailReminder' -Confirm:$false" -ForegroundColor Gray