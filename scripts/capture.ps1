# Entry point for .github/workflows/capture.yml.
#
# The harness itself is scripts/capture-l1.ps1; this file existed as a separate script and was lost
# from every branch, so capture.yml failed at its first step ("cannot find ./scripts/capture.ps1")
# while l1-timed.yml kept working. It forwards every argument it is given, so a caller that passes
# only -Clips behaves exactly like a direct call to capture-l1.ps1.
param(
  [string]$Clips = 'CAP-03'
)
$ErrorActionPreference = 'Stop'
$harness = Join-Path $PSScriptRoot 'capture-l1.ps1'
if (-not (Test-Path $harness)) { throw ('ENTRYPOINT-MISSING ' + $harness) }
Write-Host ('ENTRYPOINT capture.ps1 -> capture-l1.ps1 Clips=' + $Clips)
& $harness -Clips $Clips
exit $LASTEXITCODE
