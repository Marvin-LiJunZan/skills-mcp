$ErrorActionPreference = "Stop"
$Root = "C:/JunzanLi_project/skills_mcp"
$Python = Join-Path $Root "python/envs/ccc-docling/Scripts/python.exe"
$Script = Join-Path $Root "research_intelligence/scripts/daily_pipeline.py"
$TaskName = "SkillsMCP-DailyResearchIntelligence"

if (!(Test-Path $Python)) { throw "CCC Python environment not found: $Python" }
if (!(Test-Path $Script)) { throw "Pipeline script not found: $Script" }

$Action = New-ScheduledTaskAction -Execute $Python -Argument ('"' + $Script + '" --lookback-days 7 --max-per-query 10 --max-downloads 5') -WorkingDirectory $Root
$Trigger = New-ScheduledTaskTrigger -Daily -At 8:30am
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 3)

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Daily global and Chinese academic literature discovery, OA download, PDF-to-Markdown and research triage." -Force | Out-Null
Write-Output "Scheduled task registered: $TaskName (daily 08:30, current interactive user)"
