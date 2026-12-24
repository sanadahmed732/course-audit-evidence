# Lecture 3 shim: this branch drives the lecture 3 capture.
# Part one used capture-l3.ps1; part two uses capture-l3p2.ps1 (two windows filling the
# page box, plus VS Code pages). The workflow passes the mode in -Clips.
param(
  [string]$Clips = 'SESSION',
  [string]$OutDir = 'out'
)
$ErrorActionPreference = 'Stop'
if ($Clips -like 'P2*') {
  Write-Host ("SHIM=capture-l3p2 mode=" + $Clips)
  & (Join-Path $PSScriptRoot 'capture-l3p2.ps1') -Mode ($Clips -replace '^P2','') -OutDir $OutDir
} else {
  Write-Host ("SHIM=capture-l3 mode=" + $Clips)
  & (Join-Path $PSScriptRoot 'capture-l3.ps1') -Mode $Clips -OutDir $OutDir
}
exit $LASTEXITCODE
