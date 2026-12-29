# scripts/capture-l1.ps1 - LOADER. The one harness lives in assets/harness/capture-l1.ps1.
#
# This file used to be a second, full copy of the harness, and it drifted: on 29 Dec it was 185 KB
# of old code while assets/harness held the fixes of the whole day, so every line that pulled the
# harness from assets/ was still running the stale one. There is one source now; this file only
# forwards its arguments to it.
$ErrorActionPreference = 'Stop'
$harness = Join-Path $PSScriptRoot '..\assets\harness\capture-l1.ps1'
if (-not (Test-Path -LiteralPath $harness)) { throw ('HARNESS-MISSING ' + $harness) }
Write-Host ('HARNESS-LOADER ' + $harness)
& $harness @args
