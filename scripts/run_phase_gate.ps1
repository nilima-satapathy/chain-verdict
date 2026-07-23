# ChainVerdict phase gate (Windows helper)
# Examples:
#   .\scripts\run_phase_gate.ps1 -Phase 3-langchain-sut
#   .\scripts\run_phase_gate.ps1 -Ship
#   .\scripts\run_phase_gate.ps1 -AllCompleted

param(
    [string]$Phase = "",
    [switch]$Ship,
    [switch]$List,
    [switch]$AllCompleted,
    [switch]$Json
)

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$env:SUT_MODE = if ($env:SUT_MODE) { $env:SUT_MODE } else { "fixture" }
$env:RUN_DEEPEVAL = if ($env:RUN_DEEPEVAL) { $env:RUN_DEEPEVAL } else { "0" }
$env:LANGCHAIN_TRACING_V2 = if ($env:LANGCHAIN_TRACING_V2) { $env:LANGCHAIN_TRACING_V2 } else { "false" }

$argsList = @()
if ($List) { $argsList += "--list" }
elseif ($Ship) { $argsList += "--ship" }
elseif ($AllCompleted) { $argsList += "--all-completed" }
elseif ($Phase) { $argsList += @("--phase", $Phase) }
else {
    Write-Host "Usage: -Phase <id> | -Ship | -List | -AllCompleted"
    exit 2
}
if ($Json) { $argsList += "--json" }

python scripts/run_phase_gate.py @argsList
exit $LASTEXITCODE
