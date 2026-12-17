param([string]$PythonPath = 'python', [switch]$Force)
$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$logDirectory = Join-Path $projectRoot 'data\refresh_reports\monthly\logs'
New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$logPrefix = Join-Path $logDirectory (Get-Date -Format 'yyyyMMdd-HHmmss')
$runnerArguments = @('-m','loan_platform.monthly_refresh')
if ($Force) { $runnerArguments += '--force' }
# Background tasks do not need an open terminal or a running API server.
$process = Start-Process -FilePath $PythonPath -ArgumentList $runnerArguments -WorkingDirectory $projectRoot -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput ($logPrefix + '.out.log') -RedirectStandardError ($logPrefix + '.err.log')
exit $process.ExitCode
