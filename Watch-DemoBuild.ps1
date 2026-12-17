param(
 [Parameter(Mandatory=$true)][string]$BuildId,
 [Parameter(Mandatory=$true)][string]$EasCliPath,
 [int]$TimeoutMinutes=120
)
$ErrorActionPreference='Stop'
$projectRoot=$PSScriptRoot
$artifactDirectory=Join-Path $projectRoot 'artifacts'
New-Item -ItemType Directory -Force -Path $artifactDirectory | Out-Null
$nodePath=(Get-Command node.exe -ErrorAction Stop).Source
$env:EAS_NO_VCS='1'
$env:EAS_PROJECT_ROOT=Join-Path $projectRoot 'mobile'
Set-Location -LiteralPath $env:EAS_PROJECT_ROOT
$deadline=(Get-Date).AddMinutes($TimeoutMinutes)
$statePath=Join-Path $artifactDirectory 'college-demo-watch.json'
$metadataPath=Join-Path $artifactDirectory 'college-demo-build.json'
$utf8=New-Object System.Text.UTF8Encoding($false)
function Save-DemoState($Value){
 $pending=$statePath+'.pending'
 [System.IO.File]::WriteAllText($pending,($Value | ConvertTo-Json -Depth 15),$utf8)
 Move-Item -LiteralPath $pending -Destination $statePath -Force
}
while((Get-Date) -lt $deadline){
 try{
  $outputFile=Join-Path $artifactDirectory 'eas-status.pending.json'
  $errorFile=Join-Path $artifactDirectory 'eas-status.err.log'
  $arguments='--dns-result-order=ipv4first "'+$EasCliPath+'" build:view '+$BuildId+' --json'
  $query=Start-Process -FilePath $nodePath -ArgumentList $arguments -WorkingDirectory $env:EAS_PROJECT_ROOT -WindowStyle Hidden -PassThru -RedirectStandardOutput $outputFile -RedirectStandardError $errorFile
  if(-not $query.WaitForExit(60000)){Stop-Process -Id $query.Id;throw 'Expo status query timed out'}
  if($null -ne $query.ExitCode -and $query.ExitCode -ne 0){throw 'Expo status query failed; will retry'}
  $build=Get-Content -LiteralPath $outputFile -Raw | ConvertFrom-Json
  if($build.id -ne $BuildId -or -not $build.status){throw 'Expo returned no matching build status; will retry'}
  Move-Item -LiteralPath $outputFile -Destination $metadataPath -Force
  $state=@{build_id=$BuildId;status=$build.status;checked_at_utc=(Get-Date).ToUniversalTime().ToString('o');build_url="https://expo.dev/accounts/clgid2k27/projects/smart-financial-loans/builds/$BuildId"}
  if($build.status -eq 'FINISHED'){
   $url=if($build.artifacts.applicationArchiveUrl){$build.artifacts.applicationArchiveUrl}else{$build.artifacts.buildUrl}
   if(-not $url -or -not $url.StartsWith('https://')){throw 'Finished build has no HTTPS APK artifact yet'}
   $apk=Join-Path $artifactDirectory ('SmartLoans-college-demo-'+$BuildId.Substring(0,8)+'.apk')
   $download=$apk+'.download'
   Invoke-WebRequest -Uri $url -OutFile $download -UseBasicParsing -TimeoutSec 300
   Add-Type -AssemblyName System.IO.Compression.FileSystem
   $zip=[System.IO.Compression.ZipFile]::OpenRead($download)
   try{if(-not $zip.GetEntry('AndroidManifest.xml') -or -not $zip.GetEntry('classes.dex') -or -not $zip.GetEntry('assets/index.android.bundle')){throw 'Downloaded artifact is not the expected bundled Android app'}}finally{$zip.Dispose()}
   Move-Item -LiteralPath $download -Destination $apk -Force
   $state.apk_path=$apk;$state.download_url=$url;$state.sha256=(Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash;$state.bytes=(Get-Item -LiteralPath $apk).Length
   Save-DemoState $state
   exit 0
  }
  Save-DemoState $state
  if($build.status -in @('ERRORED','CANCELED','FINISHED_WITH_ERRORS')){exit 1}
 }catch{Save-DemoState @{build_id=$BuildId;status='RETRYING';error=$_.Exception.Message;checked_at_utc=(Get-Date).ToUniversalTime().ToString('o')}}
 Start-Sleep -Seconds 45
}
Save-DemoState @{build_id=$BuildId;status='MONITOR_TIMEOUT';checked_at_utc=(Get-Date).ToUniversalTime().ToString('o')}
exit 1
