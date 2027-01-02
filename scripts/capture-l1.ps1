# scripts/capture-l1.ps1 - LOADER. The one harness lives in assets/harness/capture-l1.ps1.
#
# This file used to be a second, full copy of the harness, and it drifted: on 29 Dec it was 185 KB
# of old code while assets/harness held the fixes of the whole day, so every line that pulled the
# harness from assets/ was still running the stale one. There is one source now; this file only
# forwards its arguments to it.
#
# NO-CAPTAKE (Main, 29 Dec): several runs died between the prestage and the take and still ended as
# "completed", with no line in the log and an old out/GUI.mp4 left on the branch for the next person
# to build on. The loader is the last thing that runs, so it checks the outcome: a run that
# prestaged but produced no CAPTAKE line is a failure and says so out loud.
#
# Note on the deadline as first written: CAPTAKE= is printed at the END of the take, minutes after
# the prestage, so a 60 s deadline for CAPTAKE itself would fail every good take. The 60 s window is
# applied to the start of the take (PRESTAGE-OK to the first BEAT_START), and CAPTAKE is required by
# the time the harness exits. A harness that hangs is caught by the job timeout, not by this file.
$ErrorActionPreference = 'Stop'
$harness = Join-Path $PSScriptRoot '..\assets\harness\capture-l1.ps1'
if (-not (Test-Path -LiteralPath $harness)) { throw ('HARNESS-MISSING ' + $harness) }
Write-Host ('HARNESS-LOADER ' + $harness)

$runId = $env:GITHUB_RUN_ID
if (-not $runId) { $runId = 'local' }
$logPath = Join-Path (Join-Path (Split-Path -Parent $PSScriptRoot) 'out') ('run-' + $runId + '.log')

$started = Get-Date
# BEATSET-PRECHECK (Main, 30 Dec): the seven text gates in scripts/check-beatset-text.py caught 178
# cursorless beats, 8 bad Python payloads and the YAML that lands doubled tonight, and nothing ran
# them automatically - the audit found no reference to the checker anywhere outside the file itself,
# so every dispatch depended on somebody remembering. A beatset that fails the checker cannot be
# captured now. This lives in the loader rather than the workflow because the loader is the first
# thing that runs and because l1-timed.yml cannot be pushed with this token.
$repoRoot = Split-Path -Parent $PSScriptRoot
# VERDICT-NOT-INHERITED (Main, 2 Jan, run 53270828294): a branch cut from another branch inherits its
# out/, and with it a verdict from a different run - capture/l16p1 began life carrying
# "PASS run=53041727683" from 31 December. The precheck below exits before the verdict check further
# down, so a refused run left that PASS sitting on the branch for anything that reads the file without
# matching the run id. Both verdict files are removed here, before anything can fail: a run that never
# reaches its own verdict now leaves no verdict at all instead of someone else's.
foreach ($vName in @('VERDICT.txt', 'PROBE-VERDICT.txt')) {
  $vPath = Join-Path (Join-Path $repoRoot 'out') $vName
  if (Test-Path -LiteralPath $vPath) {
    Remove-Item -LiteralPath $vPath -Force -ErrorAction SilentlyContinue
    Write-Host ('VERDICT-CLEARED ' + $vName + ' - inherited from an earlier run, not this one')
  }
}
$checker = Join-Path $PSScriptRoot 'check-beatset-text.py'
$cuePath = Join-Path (Join-Path $repoRoot 'out') 'CUE.txt'
$cueName = ''
if (Test-Path -LiteralPath $cuePath) { $cueName = [string](Get-Content -LiteralPath $cuePath -Raw -ErrorAction SilentlyContinue) }
$cueName = $cueName.Trim()
$bsPre = ''
if ($cueName -match '^(GUI|SESSION)-(.+)$') { $bsPre = Join-Path (Join-Path $repoRoot 'out') ('BEATSET-' + $Matches[2] + '.json') }
# NO SILENT SUBSTITUTION (Main, 30 Dec): this used to fall back to out/BEATSET.json whenever the
# cue's own beatset was missing, so a branch carrying a stale out/CUE.txt - or a cue whose file was
# never pushed - checked and filmed a DIFFERENT beatset without a word. The L40 probe branch carried
# "GUI-L49" in its CUE.txt and was prechecked against L49, which is how one lecture's defects appeared
# under another lecture's name. If the cue names a suffix, that file must exist; only a cue with no
# suffix may use out/BEATSET.json.
$bsFromCue = ($cueName -match '^(GUI|SESSION)-(.+)$')
if (-not $bsPre) { $bsPre = Join-Path (Join-Path $repoRoot 'out') 'BEATSET.json' }
if ($bsFromCue -and -not (Test-Path -LiteralPath $bsPre)) {
  Write-Host ('BEATSET-PRECHECK-NO-BEATSET cue=' + $cueName + ' expected=' + $bsPre + ' - the cue names a beatset that is not on this branch; refusing rather than checking a different one')
  exit 1
}
if ((Test-Path -LiteralPath $checker) -and (Test-Path -LiteralPath $bsPre)) {
  $pyExePre = ''
  foreach ($cand in @('python', 'py', 'python3')) {
    try { $v = (& $cand -c "print(1)" 2>&1 | Out-String); if ($LASTEXITCODE -eq 0 -and $v.Trim() -eq '1') { $pyExePre = $cand; break } } catch { }
  }
  if (-not $pyExePre) {
    # a gate that cannot run does not pass: say so and stop, rather than capture unchecked
    Write-Host 'BEATSET-PRECHECK-NO-PYTHON the beatset checker cannot run on this machine; refusing to capture unchecked'
    exit 1
  }
  # SINGLE-IMPL (Main, 30 Dec): scripts/check-single-impl.py asserts that every operation which must
  # exist once exists once, with its expected call sites - the postmortem of five failures that all
  # came from the second copy of something. It was written, proved on nineteen operations, and called
  # from nowhere. It runs here, on the harness this take will actually run, before the beatset check:
  # a second copy of a gate must stop the take, not be found afterwards.
  $singleImpl = Join-Path $PSScriptRoot 'check-single-impl.py'
  $harnessForImpl = Join-Path $repoRoot 'assets/harness/capture-l1.ps1'
  if (Test-Path -LiteralPath $singleImpl) {
    $siOut = (& $pyExePre $singleImpl $harnessForImpl 2>&1 | Out-String)
    $siRc = $LASTEXITCODE
    foreach ($siLine in ($siOut -split "`n")) { if ($siLine.Trim()) { Write-Host ('SINGLE-IMPL ' + $siLine.Trim()) } }
    if ($siRc -ne 0) {
      Write-Host 'SINGLE-IMPL-FAIL an operation that must exist once exists twice, or a declared call site changed - the harness is not one implementation and this take will not run on it'
      exit 1
    }
  } else {
    Write-Host ('SINGLE-IMPL-NO-CHECKER ' + $singleImpl + ' - the single-implementation check cannot run on this branch, refusing to capture unchecked')
    exit 1
  }
  Write-Host ('BEATSET-PRECHECK ' + $bsPre)
  $pcOut = (& $pyExePre $checker $bsPre 2>&1 | Out-String)
  $pcRc = $LASTEXITCODE
  # PRECHECK-RECORD (Main, 30 Dec): Write-Host only reaches the job console, and the job console is
  # not on the branch - so the record of which rules a beatset passed would vanish with the runner.
  # The same lines go to out/PRECHECK.txt, which is committed with out/ like every other artefact.
  $pcRec = @()
  $pcRec += ('BEATSET-PRECHECK ' + $bsPre + ' run=' + $runId)
  foreach ($pcLine in ($pcOut -split "`n")) {
    $pcT = $pcLine.Trim()
    if ($pcT -match '^[A-Z][A-Z0-9-]+ beat=' -or $pcT -match '^BEATSET-TEXT ') { Write-Host ('PRECHECK ' + $pcT); $pcRec += ('PRECHECK ' + $pcT) }
  }
  $pcVerdict = 'BEATSET-PRECHECK-PASS'
  if ($pcRc -ne 0) { $pcVerdict = 'BEATSET-PRECHECK-FAIL' }
  $pcRec += $pcVerdict
  # PROBE-PRECHECK (Main, 31 Dec): the precheck record is a film record too - a probe wrote
  # out/PRECHECK.txt on a scratch branch and only the commit said so. The beatset decides the name here
  # as well, so the loader and the harness agree on which run this is.
  $pcName = 'PRECHECK.txt'
  try { $pcBs = Get-Content -LiteralPath $bsPre -Raw | ConvertFrom-Json; if (($pcBs.probe -eq $true) -or ([string]$pcBs.session -match '^SMOKE')) { $pcName = 'PROBE-PRECHECK.txt' } } catch { }
  try { [IO.File]::WriteAllText((Join-Path (Join-Path $repoRoot 'out') $pcName), (($pcRec -join "`r`n") + "`r`n"), [Text.UTF8Encoding]::new($false)) } catch { }
  if ($pcRc -ne 0) {
    Write-Host ('BEATSET-PRECHECK-FAIL ' + $bsPre + ' - the beats listed above must be fixed before this beatset can be captured')
    exit 1
  }
  Write-Host 'BEATSET-PRECHECK-PASS'
} else {
  # NO SILENT SKIP (Main, 30 Dec): this branch used to print SKIPPED and film. The checker is not on
  # every branch - capture/l43 had no scripts/check-beatset-text.py at all, so 43/1 filmed with the
  # precheck quietly absent while the same file on main would have refused it. A gate that cannot run
  # does not pass; it says so and stops.
  Write-Host ('BEATSET-PRECHECK-NO-CHECKER checker=' + $checker + ' beatset=' + $bsPre + ' - the beatset precheck cannot run on this branch, refusing to capture unchecked')
  exit 1
}

# DISPATCH-GATES (Main, 2 Jan): PRECHECK, ENV-GATE, NEEDS-GATE, PRED-GATE and the bundle's own
# summary were NOT TESTED on lecture 16 part one - this branch carried no gate scripts, and the
# beatset was pushed straight at the workflow. They run here now, on the one path every capture goes
# through, and a refusal stops the take before the runner records a single frame.
$dg = Join-Path $PSScriptRoot 'gates/dispatch_gates.py'
if (Test-Path -LiteralPath $dg) {
  $bsLecture = 0
  try { $bsLecture = [int]((Get-Content -LiteralPath $bsPre -Raw | ConvertFrom-Json).lecture) } catch { }
  & $pyExePre $dg --beatset $bsPre --lecture $bsLecture --cue $Clips --assets (Join-Path $repoRoot 'assets')
  if ($LASTEXITCODE -ne 0) {
    Write-Host 'DISPATCH-GATES-FAIL refusing to capture'
    exit 1
  }
} else {
  Write-Host ('DISPATCH-GATES-NO-CHECKER gates=' + $dg + ' - refusing to capture unchecked')
  exit 1
}

& $harness @args
$code = $LASTEXITCODE

# TAKE-VERDICT (Main, 30 Dec): the step used to end "success" on a run whose harness threw, because
# nothing here looked at the outcome. The harness writes out/VERDICT.txt on every exit; a verdict
# that is missing or not PASS fails the step, so "completed success" means a film that passed.
$outDir = Join-Path (Split-Path -Parent $PSScriptRoot) 'out'
# PROBE-PATHS (Main, 31 Dec): a probe run writes PROBE-VERDICT.txt and PROBE.mp4 and must not be read
# as a film. The beatset says which kind of run this is - never a filename, and never a stale file:
# the decision is the same `probe:true` / session SMOKE rule the harness uses.
$isProbe = $false
if (Test-Path -LiteralPath $bsPre) {
  try { $bsObj = Get-Content -LiteralPath $bsPre -Raw | ConvertFrom-Json; $isProbe = (($bsObj.probe -eq $true) -or ([string]$bsObj.session -match '^SMOKE')) } catch { $isProbe = $false }
}
$verdictPath = Join-Path $outDir 'VERDICT.txt'
$clipName = 'GUI.mp4'
if ($isProbe) { $verdictPath = Join-Path $outDir 'PROBE-VERDICT.txt'; $clipName = 'PROBE.mp4'; Write-Host 'PROBE-LOADER probe=true clip=PROBE.mp4 verdict=PROBE-VERDICT.txt' }
$verdict = ''
if (Test-Path -LiteralPath $verdictPath) { $verdict = [string](Get-Content -LiteralPath $verdictPath -Raw -ErrorAction SilentlyContinue) }
$verdict = $verdict.Trim()
# VERDICT-RUN-ID (Main, 2 Jan, run 53270828294): freshness by file timestamp is not identity - two runs
# a minute apart both look fresh. The verdict line carries run=<id>; a reader that ignores it will take
# another run's PASS, which is how a branch inherited "PASS run=53041727683" and looked green. The id is
# checked here, in the one place that decides the step, and a verdict for another run is read as no
# verdict at all.
if ($runId -ne 'local' -and $verdict -ne '' -and ($verdict -notmatch ('run=' + [regex]::Escape([string]$runId) + '(\s|$)'))) {
  Write-Host ('VERDICT-WRONG-RUN ' + $verdict + ' - this run is ' + $runId + ', so that verdict is not this run''s')
  $verdict = ''
}
Write-Host ('TAKE-VERDICT-LOADER ' + $verdict)
# VERDICT-FRESH (Main, 30 Dec): out/ is committed to the branch, so a PASS from an earlier run is
# still sitting there when the next one starts. A verdict older than this step is not this run's.
$fresh = $false
try { if (Test-Path -LiteralPath $verdictPath) { $fresh = ((Get-Item -LiteralPath $verdictPath).LastWriteTime -ge $started.AddSeconds(-5)) } } catch { $fresh = $false }
if (-not $fresh) { Write-Host ('STEP-FAIL ' + $verdictPath + ' is missing or is not from this run'); exit 1 }
# PROBE-NAMED-VERDICT (Main, 31 Dec, run 52938302847): the harness now writes "PROBE PASS run=..." for
# a probe, and this test required the line to BEGIN with PASS - so a probe that passed its own verdict
# failed the step, and the log said PASS while GitHub said failure. The kind is stripped and checked in
# both directions: a probe verdict must say PROBE, a film verdict must not.
$vCore = $verdict
if ($isProbe) {
  if (-not $verdict.StartsWith('PROBE ')) { Write-Host ('STEP-FAIL a probe run wrote a verdict that does not say PROBE: ' + $verdict); exit 1 }
  $vCore = $verdict.Substring(6).Trim()
} elseif ($verdict.StartsWith('PROBE ')) {
  Write-Host ('STEP-FAIL a film run wrote a probe verdict: ' + $verdict); exit 1
}
if (-not $vCore.StartsWith('PASS')) {
  Write-Host 'STEP-FAIL the harness did not leave a PASS verdict'
  exit 1
}
# NO-VIDEO-IN-A-PUBLIC-REPO (Main, 2 Jan): this repository is public, and a committed take is a whole
# lecture that anyone can download without registering. The recording is moved out of out/ into the
# runner's own temp directory as soon as the verdict has been read, so the commit step only ever sees
# text evidence - verdict, session log, gate tables, hashes. VERDICT.txt still names the take and its
# md5, so a verdict stays tied to the exact recording it describes; the file itself stays in the runner.
$clipDir = $outDir
if ($env:RUNNER_TEMP) { $clipDir = $env:RUNNER_TEMP }
if ($clipDir -ne $outDir) {
  $clipSrc = Join-Path $outDir $clipName
  if (Test-Path -LiteralPath $clipSrc) {
    Move-Item -LiteralPath $clipSrc -Destination (Join-Path $clipDir $clipName) -Force
    Write-Host ('CLIP-MOVED ' + $clipName + ' -> ' + $clipDir + ' (runner only, never committed)')
  }
}
if (-not (Test-Path -LiteralPath (Join-Path $clipDir $clipName))) {
  Write-Host ('STEP-FAIL no ' + $clipName + ' in ' + $clipDir)
  exit 1
}

$txt = ''
if (Test-Path -LiteralPath $logPath) { $txt = Get-Content -LiteralPath $logPath -Raw -ErrorAction SilentlyContinue }
if ($txt -and ($txt -match 'PRESTAGE-OK') -and ($txt -notmatch 'CAPTAKE=')) {
  Write-Host ('NO-CAPTAKE the harness prestaged at ' + $logPath + ' but never logged a CAPTAKE line; any out/GUI.mp4 on this branch is from an older run')
  exit 1
}
if ($txt -and ($txt -match 'PRESTAGE-OK')) {
  $pre = $null
  $beat = $null
  foreach ($line in ($txt -split "`n")) {
    if (-not $pre -and $line -match '^(\d\d:\d\d:\d\d) PRESTAGE-OK') { $pre = $Matches[1] }
    if ($pre -and -not $beat -and $line -match '^(\d\d:\d\d:\d\d) BEAT_START=') { $beat = $Matches[1]; break }
  }
  if ($pre -and $beat) {
    $p = [datetime]::ParseExact($pre, 'HH:mm:ss', $null)
    $b = [datetime]::ParseExact($beat, 'HH:mm:ss', $null)
    $gap = ($b - $p).TotalSeconds
    if ($gap -gt 60) { Write-Host ('TAKE-START-SLOW ' + $gap + ' s from PRESTAGE-OK to the first beat') }
  }
}
exit $code
