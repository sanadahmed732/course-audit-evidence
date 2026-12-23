# Lecture 3 shim: this branch drives the two-window lecture 3 capture.
# The workflow calls this path with -Clips; that value is the mode (PROBE or SESSION).
param(
  [string]$Clips = 'SESSION',
  [string]$OutDir = 'out'
)
$ErrorActionPreference = 'Stop'
Write-Host ("SHIM=capture-l3 mode=" + $Clips)
& (Join-Path $PSScriptRoot 'capture-l3.ps1') -Mode $Clips -OutDir $OutDir
exit $LASTEXITCODE
