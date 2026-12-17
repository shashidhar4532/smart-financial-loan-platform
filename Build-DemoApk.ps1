$ErrorActionPreference='Stop'
$projectRoot=$PSScriptRoot
& (Join-Path $projectRoot 'Start-Demo.ps1')
Push-Location (Join-Path $projectRoot 'mobile')
$previousVcs=$env:EAS_NO_VCS
$previousProjectRoot=$env:EAS_PROJECT_ROOT
try{
 # This supplied workspace has no Git repository. Upload only mobile/, with
 # .easignore excluding caches, logs, environment files and local native output.
 $env:EAS_NO_VCS='1'
 $env:EAS_PROJECT_ROOT=(Get-Location).Path
 & npx.cmd --yes eas-cli@latest whoami
 if($LASTEXITCODE -ne 0){throw 'Sign in first: npx.cmd eas-cli login --browser'}
 $resolved=(& npx.cmd expo config --json | Out-String) | ConvertFrom-Json
 if(-not $resolved.extra.eas.projectId){throw 'Expo account sign-in is ready, but the first EAS project link still needs to be completed.'}
 & npx.cmd --yes eas-cli@latest build --platform android --profile college-demo
 if($LASTEXITCODE -ne 0){throw 'Expo build did not finish successfully. Read its build log before retrying; do not upgrade the account automatically.'}
}finally{
 if($null -eq $previousVcs){Remove-Item Env:EAS_NO_VCS -ErrorAction SilentlyContinue}else{$env:EAS_NO_VCS=$previousVcs}
 if($null -eq $previousProjectRoot){Remove-Item Env:EAS_PROJECT_ROOT -ErrorAction SilentlyContinue}else{$env:EAS_PROJECT_ROOT=$previousProjectRoot}
 Pop-Location
}
