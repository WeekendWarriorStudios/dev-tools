<#
.SYNOPSIS
Builds the WWS_* plugins in the neutral host project and runs their fixtures (CR-GOV-095).
.DESCRIPTION
Each plugin's suite runs in its own headless editor, all at the same time. Exits with 1 if anything fails or does not report.
#>
param(
	[string]$EngineRoot = 'A:\GE\UE_5.8',
	[string]$LogDir = (Join-Path $env:TEMP 'NeutralFixtures'),
	[string[]]$Suites = @('WWS.ModularAssembly', 'WWS.ActiveGrapple', 'WWS.StructuralDestruction', 'WWS.DirectorCore'),
	[switch]$SkipBuild
)
$ErrorActionPreference = 'Stop'
$Project = Join-Path $PSScriptRoot 'NeutralFixtureHost\NeutralFixtureHost.uproject'
if (-not $SkipBuild) {
	# The host gets its own copy. Sharing the folder would load the binaries of the title's last build instead of this one.
	foreach ($Plugin in Get-ChildItem (Join-Path $PSScriptRoot '..\Plugins') -Directory -Filter 'WWS_*') {
		robocopy $Plugin.FullName (Join-Path $PSScriptRoot "NeutralFixtureHost\Plugins\$($Plugin.Name)") /MIR /XD Binaries Intermediate /NFL /NDL /NJH /NJS /NP | Out-Null
		if ($LASTEXITCODE -ge 8) { throw "Could not copy $($Plugin.Name)" }
	}
	& (Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat') UnrealEditor Win64 Development "-Project=$Project" -WaitMutex -NoHotReload
	if ($LASTEXITCODE -ne 0) { exit 1 }
}
New-Item -ItemType Directory -Force $LogDir | Out-Null
$Editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$Runs = foreach ($Suite in $Suites) {
	$Log = Join-Path $LogDir "$Suite.log"
	if (Test-Path $Log) { Remove-Item $Log -Confirm:$false }
	$EditorArgs = "`"$Project`" -ExecCmds=`"Automation RunTests $Suite;Quit`" -unattended -nullrhi -nosplash -nosound -nopause -abslog=`"$Log`""
	$Process = Start-Process $Editor $EditorArgs -PassThru -WindowStyle Hidden
	$null = $Process.Handle
	[pscustomobject]@{ Suite = $Suite; Log = $Log; Process = $Process }
}
$Failed = $false
foreach ($Run in $Runs) {
	if (-not $Run.Process.WaitForExit(300000)) { $Run.Process.Kill(); Write-Output "$($Run.Suite): timed out"; $Failed = $true }
	$Lines = if (Test-Path $Run.Log) { Get-Content $Run.Log } else { @() }
	$Results = @($Lines | Select-String 'Test Completed\. Result=\{(\w+)\} Name=\{([^}]*)\}')
	$Passed = @($Results | Where-Object { $_.Matches[0].Groups[1].Value -eq 'Success' }).Count
	Write-Output ("{0}: {1}/{2} passed" -f $Run.Suite, $Passed, $Results.Count)
	if ($Results.Count -eq 0 -or $Passed -ne $Results.Count) {
		$Failed = $true
		$Lines | Select-String 'LogAutomationController: Error|Fatal error|Assertion failed|Ensure condition' | Select-Object -First 25 | ForEach-Object { Write-Output "  $($_.Line)" }
	}
}
exit [int]$Failed
