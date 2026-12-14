param([Parameter(Mandatory=$true)][string]$ScriptFile,[Parameter(Mandatory=$true)][string]$Target)
$ErrorActionPreference='Stop'
$psApp=New-Object -ComObject Photoshop.Application
$body=ConvertTo-Json -Compress -InputObject ([IO.File]::ReadAllText($ScriptFile))
$targetJS=ConvertTo-Json -Compress -InputObject $Target
$r=$psApp.DoJavaScript("var m=new BridgeTalk(),r='';m.target=$targetJS;m.body=$body;m.onResult=function(v){r=v.body};m.onError=function(v){r='ERROR '+v.body};m.send(240);r;")
if (!$r -or !$r.StartsWith('OK ')){throw "Premiere: $r"}
Write-Output $r
