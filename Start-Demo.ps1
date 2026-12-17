param([string]$LaptopIP,[string]$PythonPath,[switch]$Expo)
$ErrorActionPreference='Stop'
$projectRoot=$PSScriptRoot
if(-not $LaptopIP){
 $network=Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway -and $_.NetAdapter.Status -eq 'Up'} | Select-Object -First 1
 $LaptopIP=($network.IPv4Address | Select-Object -First 1).IPAddress
}
if(-not $LaptopIP -or $LaptopIP -notmatch '^\d{1,3}(\.\d{1,3}){3}$'){throw 'Connect to Wi-Fi or pass -LaptopIP with this laptop IPv4 address.'}
if(-not (Get-NetIPAddress -AddressFamily IPv4 | Where-Object IPAddress -eq $LaptopIP)){throw 'LaptopIP is not assigned to this laptop.'}
if(-not $PythonPath){
 $preferred=Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
 $PythonPath=if(Test-Path -LiteralPath $preferred){$preferred}else{(Get-Command python.exe -ErrorAction Stop).Source}
}
$nodePath=(Get-Command node.exe -ErrorAction Stop).Source
$apiAddress="http://${LaptopIP}:3000/api"
$envFile=Join-Path $projectRoot 'mobile\.env'
$envText=if(Test-Path -LiteralPath $envFile){Get-Content -LiteralPath $envFile -Raw}else{''}
if($envText -match '(?m)^EXPO_PUBLIC_API_URL='){$envText=$envText -replace '(?m)^EXPO_PUBLIC_API_URL=.*$',"EXPO_PUBLIC_API_URL=$apiAddress"}else{$envText+="`r`nEXPO_PUBLIC_API_URL=$apiAddress`r`n"}
Set-Content -LiteralPath $envFile -Value $envText -Encoding UTF8
$easFile=Join-Path $projectRoot 'mobile\eas.json'
$eas=Get-Content -LiteralPath $easFile -Raw | ConvertFrom-Json
$eas.build.'college-demo'.env | Add-Member -NotePropertyName EXPO_PUBLIC_API_URL -NotePropertyValue $apiAddress -Force
$eas | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $easFile -Encoding UTF8
$logs=Join-Path $projectRoot 'mobile\.expo\run-logs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
function Start-DemoService([int]$ServicePort,[string]$Executable,[string]$ServiceArguments,[string]$Directory,[string]$LogName){
 $listener=Get-NetTCPConnection -LocalPort $ServicePort -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
 if($listener){return $listener.OwningProcess}
 $process=Start-Process -FilePath $Executable -ArgumentList $ServiceArguments -WorkingDirectory $Directory -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logs "$LogName.out.log") -RedirectStandardError (Join-Path $logs "$LogName.err.log") -PassThru
 return $process.Id
}
$pythonId=Start-DemoService 8000 $PythonPath '-m uvicorn loan_platform.service:app --host 127.0.0.1 --port 8000' $projectRoot 'python'
$expressId=Start-DemoService 3000 $nodePath 'src/server.js' (Join-Path $projectRoot 'backend') 'express'
$expoListener=Get-NetTCPConnection -LocalPort 8081 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
$expoId=if($expoListener){$expoListener.OwningProcess}else{$null}
if($Expo){$expoId=Start-DemoService 8081 $nodePath 'node_modules/expo/bin/cli start --go --lan' (Join-Path $projectRoot 'mobile') 'expo'}
@{python=$pythonId;express=$expressId;expo=$expoId;lan=$LaptopIP} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $logs 'processes.json') -Encoding UTF8
$healthy=$false
for($attempt=0;$attempt -lt 20;$attempt++){
 try{$response=Invoke-RestMethod "$apiAddress/health" -TimeoutSec 3;if($response.ok -and $response.data.status -eq 'ok'){$healthy=$true;break}}catch{}
 Start-Sleep -Milliseconds 500
}
if(-not $healthy){throw "API did not become healthy. Check $logs and whether port 3000 belongs to another service."}
if($Expo){
 $metroReady=$false
 for($attempt=0;$attempt -lt 40;$attempt++){
  try{
   $metroResponse=Invoke-WebRequest "http://${LaptopIP}:8081/status" -UseBasicParsing -TimeoutSec 2
   $metroStatus=if($metroResponse.Content -is [byte[]]){[System.Text.Encoding]::UTF8.GetString($metroResponse.Content)}else{[string]$metroResponse.Content}
   if($metroStatus.Trim() -eq 'packager-status:running'){$metroReady=$true;break}
  }catch{}
  Start-Sleep -Milliseconds 500
 }
 if(-not $metroReady){throw "API is healthy, but Expo did not become ready. Check $logs\expo.err.log and expo.out.log."}
}
Write-Output "Demo API ready: $apiAddress"
Write-Output "Products: $($response.data.products)"
Write-Output 'Keep the laptop awake and connect the phone to the same Wi-Fi.'
Write-Output 'In the installed app: Settings > Demo server > enter this API address > Test and save connection.'
if($Expo){Write-Output "Expo Go URL: exp://${LaptopIP}:8081"}
