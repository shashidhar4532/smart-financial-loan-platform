param([string]$PythonPath = (Get-Command python.exe -ErrorAction Stop).Source)
$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$PythonPath = (Resolve-Path -LiteralPath $PythonPath).Path
& $PythonPath -c 'import requests, bs4, pydantic, fastapi, pypdf'
if ($LASTEXITCODE -ne 0) { throw 'The selected Python environment is missing project dependencies.' }
$taskName = 'SmartLoans-MonthlyRefresh-' + ((Get-FileHash -LiteralPath (Join-Path $projectRoot 'loan_platform\monthly_refresh.py') -Algorithm SHA256).Hash.Substring(0,8))
# The stable registration name is persisted to allow idempotent updates.
$settingsPath = Join-Path $projectRoot 'data\refresh_reports\monthly\schedule.json'
if (Test-Path -LiteralPath $settingsPath) { $taskName = (Get-Content -LiteralPath $settingsPath -Raw | ConvertFrom-Json).task_name }
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and $existing.Description -notlike "SmartLoans refresh for $projectRoot*") { throw 'A different scheduled task uses this name.' }
$scriptPath = Join-Path $projectRoot 'Run-MonthlyRefresh.ps1'
$arguments = '-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + $scriptPath + '" -PythonPath "' + $PythonPath + '"'
$action = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -Argument $arguments -WorkingDirectory $projectRoot
$firstRun = (Get-Date).Date.AddDays(1).AddHours(11)
# A cheap local due-date check each day catches missed/offline runs. Bank sources
# are contacted only once the Python runner's 30-day due date has arrived.
$timer = New-ScheduledTaskTrigger -Daily -At $firstRun
$login = New-ScheduledTaskTrigger -AtLogOn -User ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
$principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($timer,$login) -Principal $principal -Settings $settings -Description "SmartLoans refresh for $projectRoot; checks all configured sources every 30 days; preserves failed records." -Force | Out-Null
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $settingsPath) | Out-Null
Export-ScheduledTask -TaskName $taskName | Set-Content -LiteralPath (Join-Path (Split-Path -Parent $settingsPath) 'scheduled-task.xml') -Encoding Unicode
Get-ScheduledTask -TaskName $taskName -ErrorAction Stop | Out-Null
@{task_name=$taskName;python=$PythonPath;interval_days=30;first_timer_check=$firstRun.ToString('o');catch_up='Daily 11 AM and at logon, if due';project_root=$projectRoot} | ConvertTo-Json | Set-Content -LiteralPath $settingsPath -Encoding UTF8
Write-Output "Installed $taskName. Refresh interval: 30 days. Due checks: daily at 11 AM and at login."
