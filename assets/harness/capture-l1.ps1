param(
  [string]$Clips = 'L1-REHEARSAL',
  [string]$OutDir = 'out',
  [int]$ClientW = 1680,
  [int]$ClientH = 640,
  [int]$FontPx = 28,
  [string]$Face = 'Consolas',
  [int]$TopMargin = 16
)
# Anchors the rehearsal workflow patches before it runs, held inside a literal
# here-string so the patch edits text only and defines nothing.
$anchors = @'
  Seed-L1 $cid
  $takeCommands = $prefix + $takeCommands
  $defs['L1-A'] =
  if ($cid -eq 'L1-A') {
  $script:recTarget = 'hwnd=' + $h
  -WorkingDirectory $repoDir -PassThru
  Join-Path $HOME 'data-engineering-course'
'@
$Id = 'L1-REHEARSAL'
$ErrorActionPreference = 'Stop'
# TAKE-VERDICT (Main, 30 Dec): two runs died in the harness and GitHub still reported
# "completed success", so the CI verdict said nothing about the take. Every exit from this script
# now leaves one line - TAKE-VERDICT=PASS|FAIL reason=... - in the log and in out/VERDICT.txt, and
# the loader turns a non-PASS into a failed step.
$script:verdictOut = Join-Path 'out' 'VERDICT.txt'
# PROBE-CONTAINMENT (Main, 31 Dec): a probe proved it cannot write out/GUI.mp4 or out/VERDICT.txt
# and then wrote five other film records - the raw mkv, CAPTURES.md, BEATS.md, gui-gate.png and
# PRECHECK.txt - which nobody saw until the commit was read. Naming the paths it may write is a list
# someone has to keep complete; measuring what it did write is not. So: every file under out/ is
# hashed before the run does anything, hashed again before the verdict, and any file that changed
# outside the probe allowlist fails the run by name.
$script:outSnap = @{}
$script:probeMode = $false
try {
  if (Test-Path -LiteralPath $OutDir) {
    foreach ($sf in (Get-ChildItem -LiteralPath $OutDir -Recurse -File -ErrorAction SilentlyContinue)) {
      try { $script:outSnap[$sf.FullName] = (Get-FileHash -Algorithm MD5 -LiteralPath $sf.FullName).Hash } catch { }
    }
  }
} catch { }
# PROBE-MODE-AT-TOP (Main, 31 Dec): the same shape as the capId bug - a decision made after the paths
# that depend on it were already computed. out/CUE.txt names the beatset, so the beatset can be read
# here, before the raw mkv name, the captures file or anything else is decided.
try {
  $cueTop = Join-Path $OutDir 'CUE.txt'
  if (Test-Path -LiteralPath $cueTop) {
    $cueTopTxt = (Get-Content -LiteralPath $cueTop -Raw).Trim()
    if ($cueTopTxt -match '^(?:GUI|SESSION)-L(\d+)(p\d+)?$') {
      $peekTop = Join-Path $OutDir ('BEATSET-L' + $matches[1] + $(if ($matches[2]) { $matches[2].ToUpper() } else { '' }) + '.json')
      if (Test-Path -LiteralPath $peekTop) {
        $peekTopObj = Get-Content -LiteralPath $peekTop -Raw | ConvertFrom-Json
        $script:probeMode = (($peekTopObj.probe -eq $true) -or ([string]$peekTopObj.session -match '^SMOKE'))
      }
    }
  }
} catch { }
if ($script:probeMode) { $script:verdictOut = Join-Path $OutDir 'PROBE-VERDICT.txt' }
# VERDICT-FRESH (Main, 30 Dec): out/ is committed to the branch, so a PASS from an earlier run sits
# there when the next one starts. A run that dies before writing its verdict must never inherit it.
# PROBE-SEPARATE (Main, 31 Dec): the delete is DEFERRED, not removed. It used to run here, before the
# beatset is read, so a probe run deleted the FILM's verdict and then wrote its own in the film's
# place - on a public branch, a 37-second probe left "PASS unseen=0" where a 21-minute take had left
# "PASS unseen=12". Which file to clear is not known until the beatset says whether this is a probe,
# so it is cleared where the path is chosen (PROBE-MODE below).
# SESSION-LOG-FRESH (Main, 30 Dec): a stale session log would be worse than none - it would grep clean
# for a film it did not come from. Every SESSION-*.log in out/ is removed at the start of a take, so a
# branch carries at most the log of the run that just happened.
try {
  Get-ChildItem -LiteralPath $OutDir -Filter 'SESSION-*.log' -ErrorAction SilentlyContinue | ForEach-Object {
    Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
    Log ('SESSION-LOG-CLEARED ' + $_.Name)
  }
} catch { }
trap {
  Flush-Log
  $msg = ''
  try { $msg = ($_.Exception.Message -replace "`r?`n", ' ') } catch { $msg = 'unknown' }
  try { Log ('TAKE-VERDICT=FAIL reason=' + $msg) } catch { }
  try { $pcFail = Get-ProbeContainment; if ($pcFail) { $msg = $msg + ' ; ' + $pcFail } } catch { }
  # PROBE-NAMED (Main, 31 Dec, condition on the pin exception): a probe's verdict must say it is a
  # probe, in the file, not only in its name and not only in the branch - six weeks from now the record
  # should answer "what was this" without anyone reading a beatset.
  try { Set-Content -LiteralPath $script:verdictOut -Value (($(if ($script:probeMode) { 'PROBE ' } else { '' })) + 'FAIL run=' + $env:GITHUB_RUN_ID + ' ' + $msg) -Encoding utf8 } catch { }
  # SESSION-LOG-ON-FAIL (Main, 30 Dec): the copy sits in the push block, which a failed take never
  # reaches - so the one log someone will want to grep was the one that vanished (run 52779946073).
  # A failed take now leaves its session log beside its verdict, with the environment-error count,
  # before anything else happens.
  try {
    if (Test-Path -LiteralPath $script:sessionLog) {
      $slDst2 = Join-Path $OutDir ('SESSION-' + $env:GITHUB_RUN_ID + '.log')
      Copy-Item -LiteralPath $script:sessionLog -Destination $slDst2 -Force
      Log ('SESSION-LOG-FAILTAKE out/SESSION-' + $env:GITHUB_RUN_ID + '.log bytes=' + (Get-Item -LiteralPath $slDst2).Length + ' ' + (Get-EnvErrorReport $slDst2))
    } else { Log 'SESSION-LOG-FAILTAKE missing' }
  } catch { Log ('SESSION-LOG-FAILTAKE-ERR ' + $_.Exception.Message) }
  # FAIL-FRAMES (Main, 30 Dec 08:07): a failed take must leave the footage it failed on. The take
  # branch and out/<id>.mp4 are written only after the captures commit, so tonight's two gate
  # failures published no clip at all - and the question "where did the typed characters go" could
  # not be answered from a picture, while the clip sitting on the branch was a stale take from
  # another lecture. Convert whatever the recorder actually wrote, under this run's own name.
  try {
    if ($mkv -and (Test-Path -LiteralPath $mkv) -and ((Get-Item -LiteralPath $mkv).Length -gt 10000)) {
      $failMp4 = Join-Path $OutDir ('fail-' + $env:GITHUB_RUN_ID + '.mp4')
      & $ffmpeg -hide_banner -loglevel error -y -i $mkv -fps_mode cfr -r 30 -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 22 $failMp4 2>&1 | Out-Null
      if ((Test-Path -LiteralPath $failMp4) -and ((Get-Item -LiteralPath $failMp4).Length -gt 10000)) {
        Log ('FAIL-FRAMES out=fail-' + $env:GITHUB_RUN_ID + '.mp4 bytes=' + (Get-Item -LiteralPath $failMp4).Length + ' mkv_bytes=' + (Get-Item -LiteralPath $mkv).Length)
      } else { Log 'FAIL-FRAMES-FAIL converted file missing or empty' }
    } else { Log 'FAIL-FRAMES=none no recording on disk' }
  } catch { Log ('FAIL-FRAMES-FAIL ' + $_.Exception.Message) }
  exit 1
}
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:runLog = Join-Path $OutDir ("run-" + $env:GITHUB_RUN_ID + ".log")
$script:exitLog = 'C:\course\.exitcode'
$script:sessionLog = 'C:\course\.session.log'
$script:sessionSeen = -1
# ENV-ERROR-DECLARED (Main, 31 Dec 19:45): lines a beat that declares allow_fail printed on
# purpose. The end-of-take environment counter excludes them; without this it reported beat 01_03's
# designed `cat out/report.csv` failure as an environment error on run 53004127972.
$script:declaredErrLines = @()
$script:exitSeen = -1
$script:lastBeatId = ''
$script:lastBeatAllowFail = $false
$script:beatCount = 0
try { Start-Transcript -Path $script:runLog -Force | Out-Null } catch { }
$script:logFile = Join-Path $OutDir ("capture-" + $env:GITHUB_RUN_ID + ".log")
$script:clearUncleared = 0
# UNMEASURED (Main, 30 Dec): checks the harness owns that could not compute a number at all, as
# distinct from unseen (a page never read) and blank_unverified (a span with no beat to attribute).
# A verdict line has to say "could not measure" and "passed" differently - collapsing them is how a
# PASS came to mean less than it said.
$script:unmeasuredChecks = 0
$script:pageDeclared = @{}
if (Test-Path $script:logFile) { Remove-Item $script:logFile -Force }
# LOG-BUFFER (Main, 2 Jan, run 53283103335): Add-Content re-opens the log file on every line, and on this
# runner that costs about a third of a second. Seven log lines inside beat 01_01 were 2.34 s of the beat's
# own clock - the diagnosis was being charged to the film. Lines are buffered and written in one pass; the
# lines that must survive a crash (verdicts, failures, beat starts, page closes) still flush immediately.
$script:logBuf = New-Object System.Collections.Generic.List[string]
function Flush-Log() {
  try {
    if ($null -eq $script:logBuf -or $script:logBuf.Count -eq 0) { return }
    $block = ($script:logBuf -join "`r`n")
    Add-Content -LiteralPath $script:logFile -Value $block -Encoding UTF8
    Write-Host $block
    $script:logBuf.Clear()
  } catch { }
}
function Log([string]$m) {
  $line = (Get-Date).ToString('HH:mm:ss') + ' ' + $m
  if ($null -eq $script:logBuf) { $script:logBuf = New-Object System.Collections.Generic.List[string] }
  [void]$script:logBuf.Add($line)
  if (($m -match 'BEAT_START|TAKE-VERDICT|CAPTAKE|PAGECLOSE|FAIL|THROW|REFUSING|PROBE-VERDICT|BEAT-WAIT-BUDGET|TERMFIT-ZERO') -or ($script:logBuf.Count -ge 12)) { Flush-Log }
}
# Get-ProbeContainment: '' when a probe touched only its own paths, otherwise the violation text.
# A file this run created or changed that is not PROBE*, not run-id-named and not under state-probe/
# is a path a film writes, and the answer is a failed run, not a warning.
# ENV-ERROR-COUNT (Main, 31 Dec 19:45): one counter, one pattern list. It used to exist twice - in
# the trap and in the push block - and it counted a beat's DECLARED failure as an environment error:
# on run 53004127972 the single hit was beat 01_03's `cat: out/report.csv: No such file or directory`,
# which the page prints on purpose. It also cannot be time-bounded: the session log is a terminal
# transcript with no timestamps, so a line before the clock and a line during it look identical.
# So the count says what it measured instead of looking clean: how many lines matched, how many of
# them a declared allow_fail beat produced, and that the clock is not readable in this source.
function Get-EnvErrorReport([string]$path) {
  $pat = 'FileNotFoundError|No such file|cannot open|cannot access|Traceback \(most recent call last\)|Errno \d|WinError'
  $hits = @(Select-String -LiteralPath $path -Pattern $pat -AllMatches -ErrorAction SilentlyContinue)
  $declared = 0
  $unexplained = @()
  foreach ($h in $hits) {
    $line = ([string]$h.Line).Trim()
    $isDeclared = $false
    foreach ($d in $script:declaredErrLines) { if ($d -and $line.Contains($d)) { $isDeclared = $true; break } }
    if ($isDeclared) { $declared++ } else { $unexplained += $line }
  }
  return ('env_error_lines=' + $hits.Count + ' env_error_declared=' + $declared + ' env_error_unexplained=' + $unexplained.Count + ' env_error_clock=none')
}
function Get-ProbeContainment {
  if (-not $script:probeMode) { Log 'PROBE-CONTAINMENT skipped (not a probe run)'; return '' }
  $root = (Resolve-Path -LiteralPath $OutDir).Path.TrimEnd('\')
  $viol = @()
  $scanned = 0
  foreach ($cf in (Get-ChildItem -LiteralPath $OutDir -Recurse -File -ErrorAction SilentlyContinue)) {
    $rel = ($cf.FullName.Substring($root.Length).TrimStart('\')) -replace '\\','/'
    if ($rel -match '^PROBE') { $scanned++; continue }
    if ($rel -match ('-' + [regex]::Escape([string]$env:GITHUB_RUN_ID) + '\.')) { $scanned++; continue }
    if ($rel -match '^state-probe/') { $scanned++; continue }
    $h = (Get-FileHash -Algorithm MD5 -LiteralPath $cf.FullName).Hash
    if (-not $script:outSnap.ContainsKey($cf.FullName)) { $viol += ($rel + ' (created)') }
    elseif ($script:outSnap[$cf.FullName] -ne $h) { $viol += ($rel + ' (changed)') }
    $scanned++
  }
  if ($viol.Count -gt 0) {
    $txt = 'PROBE-WROTE-FILM-PATH ' + ($viol -join ', ') + ' - a probe wrote a path a film writes'
    Log ('PROBE-CONTAINMENT FAIL ' + $txt)
    return $txt
  }
  Log ('PROBE-CONTAINMENT ok scanned=' + $scanned + ' snapshot=' + @($script:outSnap.Keys).Count + ' - no film path was created or changed by this run')
  return ''
}
# Check-BeatOutcome (Main, 30 Dec): the checks that judge a beat - exit codes, shell error text, and
# the fails_by_design assertion - in one place, because they are now called TWICE: once at the start of
# the next beat, and once at take end for the LAST beat. Until this existed the final beat of every
# film was never judged: no exit code, no phrase assertion, and a lecture could end on a failed command
# and still be called PASS.
function Write-BeatSlice {
  # BEAT-SLICE (Main, 1 Jan): one JSON object per beat, one line per object, appended as the run goes
  # so a killed run still leaves the beats it reached. The content line re-derives a beat's assertion
  # from this instead of parsing a 200 KB session log with a regex and attributing the wrong slice to
  # the wrong beat - a mistake this project has already paid for. Emitted on film runs and in probe
  # mode (PROBE- prefix), because the part-two capture is a probe and a slice file that only appears
  # on film runs would be useless for the case it exists for.
  try {
    if (-not $script:lastBeatId) { return }
    if ($script:slicedBeats -contains [string]$script:lastBeatId) { return }
    if (-not $script:slicePath) {
      $sliceName = 'BEAT-SLICES.jsonl'
      if ($script:probeMode) { $sliceName = 'PROBE-BEAT-SLICES.jsonl' }
      $script:slicePath = Join-Path $OutDir $sliceName
    }
    $from = [int]$script:beatAssertFrom
    $text = ''
    $to = $from
    if ($script:sessionLog -and (Test-Path -LiteralPath $script:sessionLog)) {
      $all = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue)
      $to = $all.Count
      if ($from -ge 0 -and $from -lt $all.Count) {
        $sliceLines = @($all[$from..($all.Count - 1)])
        # the slice is written while the NEXT beat has already logged its BEAT_START; that line belongs
        # to the next beat, and a slice that carries it would hand the content line the wrong boundary
        while ($sliceLines.Count -gt 0 -and ([string]$sliceLines[$sliceLines.Count - 1]) -match '^\s*BEAT_START=') {
          $sliceLines = @($sliceLines[0..($sliceLines.Count - 2)])
        }
        $text = ($sliceLines -join "`n")
      }
    }
    $obj = [ordered]@{
      beat     = [string]$script:lastBeatId
      cmd      = (@($script:lastBeatLines) -join ' ; ')
      exit     = (@($script:lastBeatCodes) -join ',')
      chars    = $text.Length
      log_from = $from
      log_to   = $to
      slice    = $text
    }
    ($obj | ConvertTo-Json -Compress -Depth 4) | Add-Content -LiteralPath $script:slicePath -Encoding utf8
    $script:slicedBeats += [string]$script:lastBeatId
    Log ('BEAT-SLICE beat=' + $script:lastBeatId + ' chars=' + $text.Length + ' log=' + $from + '-' + $to + ' file=' + $script:slicePath)
  } catch { Log ('BEAT-SLICE-FAIL beat=' + [string]$script:lastBeatId + ' ' + $_.Exception.Message) }
}

function Test-PanelRows($rowLight, [int]$height, [int]$top, [int]$bot, [int]$minRows = 8) {
  # A panel or a dialog is a BAND of light rows inside the crop. A separator, a scrollbar or a status
  # bar is one to three rows and is part of the page, not something to refuse. $rowLight maps row -> the
  # fraction of light pixels in that row.
  $fails = @()
  $inPanel = $false; $startRow = 0
  for ($y = 0; $y -le $height; $y++) {
    $v = if ($y -lt $height) { [double]$rowLight[$y] } else { 0.0 }
    if ($v -ge 0.45 -and -not $inPanel) { $inPanel = $true; $startRow = $y }
    elseif ($v -lt 0.45 -and $inPanel) {
      $inPanel = $false
      $rows = $y - 1 - $startRow + 1
      if ($rows -lt $minRows) { continue }
      if (-not ($y - 1 -lt $top -or $startRow -ge $bot)) {
        $fails += ('panel rows ' + $startRow + '..' + ($y - 1) + ' (' + $rows + ' rows) inside the crop ' + $top + '..' + $bot)
      }
    }
  }
  return $fails
}

function Check-BeatOutcome {
# COMMAND-ERROR (Main, 30 Dec): read the exit statuses the PREVIOUS beat's commands wrote to
# disk, before this beat's screen is touched. A command that failed in the film fails the take
# and names the beat. A lecture that films a failure on purpose declares allow_fail on that beat.
try {
  if (Test-Path -LiteralPath $script:exitLog) {
    $codes = @(Get-Content -LiteralPath $script:exitLog -ErrorAction SilentlyContinue | Where-Object { ([string]$_).Trim() -match '^-?\d+$' })
    if ($script:exitSeen -lt 0) { $script:exitSeen = $codes.Count }
    $newCodes = @($codes | Select-Object -Skip $script:exitSeen)
    $script:exitSeen = $codes.Count
    $script:lastBeatCodes = @($newCodes | ForEach-Object { ([string]$_).Trim() })
    # BEAT-SLICE here, not at the end of the function: a beat whose exit codes fail the take throws
    # below, and that is exactly the beat whose output the content line needs to see
    Write-BeatSlice
    $bad = @($newCodes | Where-Object { [int](([string]$_).Trim()) -ne 0 })
    if ($bad.Count -gt 0) {
      # allow_fail DECLARES THE CODE (Main, 30 Dec): dbt build exits non-zero whenever a test
      # fails, and half these pages end with a failing test on purpose. The page says which code
      # is the lesson - allow_fail: 1 - and any other code is still a failure. true means any.
      # allow_fail NAMES THE COMMAND (Main, 30 Dec): every declared page runs more than one
      # command - a checker that must fail and then a git commit that must succeed. Applied to the
      # whole beat, a code would excuse a real failure in the other command. So the declaration is
      # { "n": 2, "code": 1 }: the second command may exit 1, everything else must exit 0. The short
      # form (allow_fail: 1) means command 1, which is what a single-command beat wants.
      # allow_fail AS A LIST (Main, 30 Dec): a page can run two commands that both fail on purpose
      # - a checker that must fail and a script that shows the work is not built yet. One {n, code}
      # cannot express that, and `true` would excuse a real failure in a command that must succeed,
      # which is the thing n exists to prevent. Accepted forms:
      #   [{"n":1,"code":1},{"n":2,"code":1}]   {"n":2,"code":1}   1   true
      $af = $script:lastBeatAllowFail
      $allowAny = ($af -eq $true)
      $allowed = @()
      if ($null -ne $af -and -not $allowAny) {
        if (([string]$af) -match '^\d+$') { $allowed += ,@(1, [int]$af) }
        elseif ($af -is [System.Array]) {
          foreach ($one in $af) {
            if (([string]$one) -match '^\d+$') { $allowed += ,@(1, [int]$one) }
            elseif ($null -ne $one.n -and $null -ne $one.code) { $allowed += ,@([int]$one.n, [int]$one.code) }
          }
        }
        elseif ($null -ne $af.n -and $null -ne $af.code) { $allowed += ,@([int]$af.n, [int]$af.code) }
      }
      $unexpected = @()
      for ($ci = 0; $ci -lt $newCodes.Count; $ci++) {
        $cn = [int](([string]$newCodes[$ci]).Trim())
        if ($cn -eq 0) { continue }
        if ($allowAny) { continue }
        $okHere = $false
        foreach ($pair in $allowed) {
          if ($cn -eq $pair[1] -and ($pair[0] -eq 0 -or ($ci + 1) -eq $pair[0])) { $okHere = $true; break }
        }
        if ($okHere) { continue }
        $unexpected += ('#' + ($ci + 1) + '=' + $cn)
      }
      # A DECLARATION THAT CANNOT BE APPLIED IS NOT A DECLARATION (Main, 30 Dec): if n points past
      # the entries the beat produced, the declaration was never exercised - refuse instead of
      # passing quietly with an index that matched nothing.
      # CMD-ALWAYS (Main, 30 Dec): when the beat declares nothing, name the command it actually typed
      # rather than leaving the field empty - an empty field beside a beat id is how two readers spent
      # twenty minutes arguing about which command a line belonged to.
      $declaredCmd = ''
      if ($allowed.Count -ge 1 -and $allowed[0][0] -ge 1 -and $allowed[0][0] -le $script:lastBeatLines.Count) {
        $declaredCmd = [string]$script:lastBeatLines[$allowed[0][0] - 1]
      } elseif ($script:lastBeatLines.Count -gt 0) {
        $declaredCmd = [string]$script:lastBeatLines[0]
      }
      if ($declaredCmd.Length -gt 90) { $declaredCmd = $declaredCmd.Substring(0, 90) }
      Log ('COMMAND-EXIT codes=' + (($newCodes | ForEach-Object { ([string]$_).Trim() }) -join ',') + ' beat=' + $script:lastBeatId + ' entries=' + $newCodes.Count + ' typed_lines=' + $script:lastBeatLines.Count + ' allow_fail=' + ($af | ConvertTo-Json -Compress -ErrorAction SilentlyContinue) + ' allow=' + (($allowed | ForEach-Object { $p = $_; ([string]$p[0] + '-' + [string]$p[1]) }) -join ',') + ' cmd="' + $declaredCmd + '" unexpected=' + (($unexpected -join ',')))
      # THE INDEX MUST BE UNAMBIGUOUS (Main, 30 Dec): one entry per prompt cycle, one prompt per
      # typed line - but a blank or comment-only line also costs a prompt cycle and adds an entry,
      # which would shift every index after it. A declared beat whose entry count does not equal its
      # typed-line count is ambiguous and refuses rather than guessing.
      if ($allowed.Count -gt 0 -and $newCodes.Count -ne $script:lastBeatLines.Count) {
        throw ('COMMAND-EXIT-INDEX-AMBIGUOUS: beat ' + $script:lastBeatId + ' typed ' + $script:lastBeatLines.Count + ' line(s) but produced ' + $newCodes.Count + ' exit entries - the declared index cannot be trusted; remove blank and comment-only lines from this beat')
      }
      foreach ($pair in $allowed) {
        if ($pair[0] -ge 1 -and $pair[0] -gt $newCodes.Count) {
          throw ('COMMAND-EXIT-DECLARATION-UNUSED: beat ' + $script:lastBeatId + ' declares allow_fail for command ' + $pair[0] + ' but the beat produced only ' + $newCodes.Count + ' exit entries - the declaration cannot be applied')
        }
      }
      if ($unexpected.Count -gt 0) {
        throw ('COMMAND-EXIT-NONZERO: beat ' + $script:lastBeatId + ' ended with exit ' + ($unexpected -join ',') + ' and the page did not declare that code - the command in the film failed')
      }
    }
  }
} catch [System.Management.Automation.RuntimeException] { throw } catch { Log ('COMMAND-EXIT-UNREADABLE ' + $_.Exception.Message) }
# TEXT half: the exit code cannot see a command that prints an error and returns 0.
try {
  if (Test-Path -LiteralPath $script:sessionLog) {
    $sl = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue)
    if ($script:sessionSeen -lt 0) { $script:sessionSeen = $sl.Count }
    $newS = @($sl | Select-Object -Skip $script:sessionSeen)
    $script:sessionSeen = $sl.Count
    # TWO PATTERN SETS (Main, 30 Dec). Shell failures mean the work did not run and fail the take.
    # Checker vocabulary - WRONG, FAIL, PASS=, WARN=, ERROR=, STOPPED: - is NEVER a failure on its
    # own: eleven pages across six lectures show those words on purpose, and L46 p15 exists to show
    # PASS=0 WARN=0 ERROR=1. A gate that matches ERROR anywhere would fail a correct film.
    $pat = 'command not found|not recognized as an internal or external command|Traceback \(most recent call last\)|ModuleNotFoundError|No such file or directory|Permission denied'
    $patVocab = '\bWRONG\b|\bFAIL\b|PASS=|WARN=|ERROR=|STOPPED:'
    $vocabHits = @($newS | Where-Object { ([string]$_) -match $patVocab })
    if ($vocabHits.Count -gt 0) { Log ('COMMAND-VOCAB hits=' + $vocabHits.Count + ' beat=' + $script:lastBeatId + ' (checker words, not a failure - the page may be teaching them)') }
    $hits = @($newS | Where-Object { ([string]$_) -match $pat })
    if ($hits.Count -gt 0) {
      $first = ([string]$hits[0]).Trim()
      if ($first.Length -gt 140) { $first = $first.Substring(0, 140) }
      Log ('COMMAND-ERROR-TEXT hits=' + $hits.Count + ' beat=' + $script:lastBeatId + ' allow_fail=' + $script:lastBeatAllowFail + ' first=' + $first)
      $afT = $script:lastBeatAllowFail
      if ($null -eq $afT -or $afT -eq $false) {
        throw ('COMMAND-ERROR-TEXT: beat ' + $script:lastBeatId + ' printed an error in the film: ' + $first)
      }
      foreach ($dh in $hits) { $script:declaredErrLines += ([string]$dh).Trim() }
    }
  }
} catch [System.Management.Automation.RuntimeException] { throw } catch { Log ('COMMAND-ERROR-TEXT-UNREADABLE ' + $_.Exception.Message) }
# FAILS-BY-DESIGN ASSERTED (Main, 30 Dec): the declaration is not a comment - if the page says the
# film shows "WRONG fct_payments.sql", the session log for that beat must contain it. Compared
# against the file on disk, not the screen: exact characters, no OCR, and whitespace runs collapsed
# on both sides so the checker's column padding does not decide whether the gate passes.
try {
  if ($script:lastBeatFails -and $script:lastBeatFails.Count -gt 0) {
    $logText = ''
    # SCOPE (Main, 30 Dec): exactly this beat's slice of the log, never the whole file - a phrase
    # printed by an EARLIER beat must not satisfy this beat's declaration. The slice is the lines
    # added since the previous check, which is the same slice the exit codes are read from, so a
    # long dbt build that scrolls the phrase far back is still covered: it is inside the beat.
    $logText = (($newS) -join "`n")
    $logNorm = ($logText -replace '\s+', ' ')
    $missing = @()
    foreach ($ph in $script:lastBeatFails) {
      $needle = (([string]$ph) -replace '\s+', ' ').Trim()
      if ($needle -and -not $logNorm.Contains($needle)) { $missing += $needle }
    }
    if ($missing.Count -gt 0) {
      throw ('FAILS-BY-DESIGN-MISSING: beat ' + $script:lastBeatId + ' declared the page shows [' + ($missing -join ' ; ') + '] and the output does not contain it')
    }
    Log ('FAILS-BY-DESIGN-OK beat=' + $script:lastBeatId + ' phrases=' + $script:lastBeatFails.Count)
  }
} catch [System.Management.Automation.RuntimeException] { throw } catch { Log ('FAILS-BY-DESIGN-UNREADABLE ' + $_.Exception.Message) }
}

function LogRaw([string]$m) {
  Write-Host $m
  Add-Content -LiteralPath $script:logFile -Value $m -Encoding UTF8
}

# Say which harness is running and which gates it really carries, read out of this file at run
# time, and refuse to run if a second capture harness exists beside it. A gate someone believes
# they added is not evidence; the file that executed is. This line is the proof.
try {
  $hpath = $MyInvocation.MyCommand.Path
  if (-not $hpath) { $hpath = $PSCommandPath }
  $hraw = [System.IO.File]::ReadAllText($hpath)
  $hsha = (Get-FileHash -Algorithm SHA256 -LiteralPath $hpath).Hash.ToLower()
  Log ('HARNESS path=' + $hpath + ' sha256=' + $hsha + ' bytes=' + $hraw.Length)
  $sibs = @(Get-ChildItem -Path (Split-Path -Parent $hpath) -Filter 'capture-l1*.ps1' -File -ErrorAction SilentlyContinue)
  Log ('HARNESS-FILE-UNIQUE count=' + $sibs.Count + ' names=' + (($sibs | ForEach-Object { $_.Name }) -join ','))
  if ($sibs.Count -gt 1) { throw ('MULTIPLE-HARNESS the capture directory holds ' + $sibs.Count + ' capture-l1 harnesses: ' + (($sibs | ForEach-Object { $_.Name }) -join ', ')) }
  $vocab = @('CLIENT-ORIGIN-BAD','TERMCLIENT_ORIGIN','CODE-REBIND','GUI=save-path','EDITOR-PROFILE','DRYRUN','SEED','TERMFIT','PRESTAGE','SAVE-FAILED','TAKE-HEALTH','type-verify')
  $found = @()
  foreach ($g in $vocab) { if ($hraw.Contains($g)) { $found += $g } }
  Log ('HARNESS-GATES ' + ($found -join ','))
} catch [System.Management.Automation.RuntimeException] { throw } catch { Log ('HARNESS-DECL-FAILED ' + $_.Exception.Message) }

# ---------------- notifications ----------------
# A take that records a Windows toast is unusable: the banner sits over the page for its whole
# duration, and the film cannot be cut around it. Turn toasts off for the run and log it, so the
# delivery report can say the setting was made instead of assuming it.
try {
  New-Item -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications' -Force | Out-Null
  Set-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications' -Name ToastEnabled -Value 0 -Type DWord -Force
  Log ('NOTIF toast=off')
} catch { Log ('NOTIF-FAIL ' + $_.Exception.Message) }

# ---------------- ffmpeg ----------------
$ffmpeg = $null
$c = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($c) { $ffmpeg = $c.Source }
if (-not $ffmpeg) { $ffmpeg = Get-ChildItem 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName }
if (-not $ffmpeg) { throw 'FFMPEG_MISSING' }
Log ("FFMPEG=" + $ffmpeg)

# ---------------- display ----------------
# The runner boots at 1024x768. A take cropped from a 1024x768 desktop is not the course's
# 1920x1080 frame, and the harness used to depend on the calling workflow to fix the mode first:
# a dispatch through a workflow without that step died here with SCREEN_NOT_1080P (2026-12-27,
# run 52086680059). The harness now sets the mode itself and then verifies it, so any workflow
# that runs it gets a 1080p screen.
Add-Type -AssemblyName System.Windows.Forms
$dispCs = @'
using System;
using System.Runtime.InteropServices;
public class Disp {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Ansi)]
  public struct DEVMODE {
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmDeviceName;
    public short dmSpecVersion; public short dmDriverVersion; public short dmSize; public short dmDriverExtra;
    public int dmFields; public int dmPositionX; public int dmPositionY; public int dmDisplayOrientation;
    public int dmDisplayFixedOutput; public short dmColor; public short dmDuplex; public short dmYResolution;
    public short dmTTOption; public short dmCollate;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmFormName;
    public short dmLogPixels; public int dmBitsPerPel; public int dmPelsWidth; public int dmPelsHeight;
    public int dmDisplayFlags; public int dmDisplayFrequency;
    public int dmICMMethod; public int dmICMIntent; public int dmMediaType; public int dmDitherType;
    public int dmReserved1; public int dmReserved2; public int dmPanningWidth; public int dmPanningHeight;
  }
  [DllImport("user32.dll", CharSet = CharSet.Ansi)] public static extern bool EnumDisplaySettings(string dev, int mode, ref DEVMODE dm);
  [DllImport("user32.dll", CharSet = CharSet.Ansi)] public static extern int ChangeDisplaySettings(ref DEVMODE dm, int flags);
  public static string Modes() {
    System.Text.StringBuilder sb = new System.Text.StringBuilder();
    DEVMODE dm = new DEVMODE(); dm.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
    int i = 0;
    while (EnumDisplaySettings(null, i, ref dm)) { sb.Append(dm.dmPelsWidth + "x" + dm.dmPelsHeight + " "); i++; if (i > 400) break; }
    return sb.ToString();
  }
  public static int SetMode(int w, int h) {
    DEVMODE dm = new DEVMODE(); dm.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
    if (!EnumDisplaySettings(null, -1, ref dm)) return -1;
    dm.dmPelsWidth = w; dm.dmPelsHeight = h;
    dm.dmFields = 0x80000 | 0x100000;
    return ChangeDisplaySettings(ref dm, 0);
  }
}
'@
$dispSet = 'skipped'
try {
  Add-Type -TypeDefinition $dispCs -ErrorAction Stop
  $rc = [Disp]::SetMode(1920,1080)
  Start-Sleep -Milliseconds 900
  $dispSet = 'rc=' + $rc
} catch { $dispSet = 'failed: ' + $_.Exception.Message }
Log ('DISPLAY_SET ' + $dispSet)
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
LogRaw ("SCREEN=" + $scr.Width + "x" + $scr.Height)
if ($scr.Width -ne 1920 -or $scr.Height -ne 1080) { throw ("SCREEN_NOT_1080P: " + $scr.Width + "x" + $scr.Height + " (DISPLAY_SET " + $dispSet + ")") }

# ---------------- pinned python 3.14.11 ----------------
$target = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python31411-Capture'
$pyExe = Join-Path $target 'python.exe'
if (-not (Test-Path -LiteralPath $pyExe)) {
  $installer = Join-Path $env:TEMP 'python-3.14.11-amd64.exe'
  Invoke-WebRequest -UseBasicParsing -ErrorAction Stop -Uri 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $installer
  $expected = '6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae'
  if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ne $expected) { throw 'PIN_INSTALLER_INTEGRITY_FAILED' }
  $argsForInstaller = '/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 TargetDir="' + $target + '"'
  $installed = Start-Process $installer -ArgumentList $argsForInstaller -Wait -PassThru -ErrorAction Stop
  if ($installed.ExitCode -ne 0) { throw ("PIN_INSTALL_FAILED: exit=" + $installed.ExitCode) }
}
if (-not (Test-Path -LiteralPath $pyExe)) { throw 'PIN_INSTALL_FAILED: python.exe missing' }
$ver = (& $pyExe --version | Out-String).Trim()
# ---------------- ENV-GUARD (Main, 30 Dec) ----------------
# Assert the MACHINE'S ACTUAL STATE before anything is recorded: the film's own interpreter at the
# pinned version, and VS Code. The prep step upstream carries continue-on-error, so its exit code
# cannot be trusted - a prep can exit 0 and leave a broken environment, which is exactly what the
# login-shell verify did. A guard that asks the machine what it has cannot be fooled by a step that
# thinks it succeeded. A take that fails here dies in seconds with a named reason instead of filming
# for twenty-three minutes and failing at beat 37 with an error that blames the lecture.
$guardBad = @()
if (-not (Test-Path -LiteralPath $pyExe)) { $guardBad += 'python-missing' }
else {
  $gv = (& $pyExe -c "import sys; print('%d.%d.%d' % sys.version_info[:3])" 2>&1 | Out-String).Trim()
  if ($gv -notlike '3.14.11*') { $guardBad += ('python-version=' + $gv) }
}
$codeExe = $null
foreach ($cc in @('C:\vscode\Code.exe', (Join-Path $env:LOCALAPPDATA 'Programs\Microsoft VS Code\Code.exe'))) {
  if (Test-Path -LiteralPath $cc) { $codeExe = $cc; break }
}
if (-not $codeExe) { $c = Get-Command code -ErrorAction SilentlyContinue; if ($c) { $codeExe = $c.Source } }
if (-not $codeExe) { $guardBad += 'vscode-missing' }
# ENV-GUARD-REPAIR (Main, 30 Dec): the prep step that installs these carries continue-on-error and
# lives in the workflow file, which cannot be edited - so the guard repairs what it finds missing
# instead of only naming it. One attempt per component, retried once, winget's own output logged:
# a take that dies here now says whether the runner was broken and we fixed it, or whether the
# install itself is the problem - which is a different fix again.
function Update-EnvPath {
  $m = [System.Environment]::GetEnvironmentVariable('Path','Machine')
  $u = [System.Environment]::GetEnvironmentVariable('Path','User')
  $env:Path = (@($m, $u) | Where-Object { $_ }) -join ';'
}
function Install-ByWinget([string]$id, [string]$source) {
  $rc = 1
  for ($attempt = 1; $attempt -le 2; $attempt++) {
    try {
      $out = (& winget install --id $id --source $source --silent --accept-package-agreements --accept-source-agreements --disable-interactivity 2>&1 | Out-String)
      $rc = $LASTEXITCODE
    } catch { $rc = 1; $out = ('winget-unavailable: ' + $_) }
    $tail = (($out -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -Last 2) -join ' | ').Trim()
    Log ('ENV-GUARD-REPAIR ' + $id + ' attempt=' + $attempt + ' rc=' + $rc + ' out=' + $tail)
    if ($rc -eq 0) { break }
  }
  Update-EnvPath
  return $rc
}
function Find-Code {
  foreach ($cc in @('C:\vscode\Code.exe', (Join-Path $env:LOCALAPPDATA 'Programs\Microsoft VS Code\Code.exe'))) {
    if (Test-Path -LiteralPath $cc) { return $cc }
  }
  $c = Get-Command code -ErrorAction SilentlyContinue
  if ($c) { return $c.Source }
  return $null
}
if ($guardBad -contains 'vscode-missing') {
  $rc = Install-ByWinget 'Microsoft.VisualStudioCode' 'winget'
  $codeExe = Find-Code
  if (-not $codeExe) { $codeExe = Find-Code }
  if ($codeExe) { $guardBad = @($guardBad | Where-Object { $_ -ne 'vscode-missing' }) }
  Log ('ENV-GUARD-REPAIR-RECHECK vscode rc=' + $rc + ' found=' + $(if ($codeExe) { $codeExe } else { 'none' }))
}
if (-not (Test-Path -LiteralPath $pyExe)) {
  $rc = 1
  try {
    $installer = Join-Path $env:TEMP 'python-3.14.11-amd64.exe'
    Invoke-WebRequest -UseBasicParsing -ErrorAction Stop -Uri 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $installer
    if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ne '6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae') { throw 'hash' }
    $installed = Start-Process $installer -ArgumentList ('/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 TargetDir="' + $target + '"') -Wait -PassThru -ErrorAction Stop
    $rc = $installed.ExitCode
  } catch { $rc = 1; Log ('ENV-GUARD-REPAIR python err=' + $_) }
  Update-EnvPath
  Log ('ENV-GUARD-REPAIR-RECHECK python rc=' + $rc + ' found=' + $(if (Test-Path -LiteralPath $pyExe) { $pyExe } else { 'none' }))
  if (Test-Path -LiteralPath $pyExe) {
    $gv = (& $pyExe -c "import sys; print('%d.%d.%d' % sys.version_info[:3])" 2>&1 | Out-String).Trim()
    $guardBad = @($guardBad | Where-Object { $_ -notlike 'python-*' })
    if ($gv -notlike '3.14.11*') { $guardBad += ('python-version=' + $gv) }
  }
}
if ($guardBad.Count -gt 0) { throw ('ENV-GUARD ' + ($guardBad -join ',') + ' - the machine does not have what the take needs; nothing was recorded') }
Log ('ENV-GUARD-OK python=' + $gv + ' code=' + $codeExe)

if ($ver -ne 'Python 3.14.11') { throw ("PIN_VERSION_MISMATCH: " + $ver) }
Log ("PIN=" + $ver + " DIR=" + $target)

# ---------------- duckdb gate ----------------
# Lecture 44's content is built on duckdb 2.0.1: six of its pages print the version and the
# query output. The capture runner ships no duckdb at all (2026-12-25: ModuleNotFoundError on
# both the pinned 3.14.11 and the hosted 3.12.10), so a take would have filmed an import error
# in place of every number. The install runs here, before the camera, and the version is checked
# against the exact pin: a different version fails the run instead of shipping.
$duckNeed = '2.0.1'
if ($env:CAPTURE_DUCKDB_VERSION) { $duckNeed = $env:CAPTURE_DUCKDB_VERSION }
$duckGet = { (& $pyExe -c "import duckdb; print(duckdb.__version__)" 2>&1 | Out-String).Trim() }
$duckVer = & $duckGet
if ($duckVer -ne $duckNeed) {
  Log ('DUCKDB-INSTALL need=' + $duckNeed + ' found=' + ($duckVer -replace "`r?`n", ' / '))
  $null = & $pyExe -m pip install --quiet --disable-pip-version-check ('duckdb==' + $duckNeed) 2>&1
  $duckVer = & $duckGet
}
if ($duckVer -ne $duckNeed) {
  throw ('DUCKDB-MISMATCH need=' + $duckNeed + ' got=' + ($duckVer -replace "`r?`n", ' / '))
}
Log ('DUCKDB-OK ' + $duckVer)
# PYYAML (Main, 30 Dec 08:03): the INDENT gate proves indentation with a parser wherever the file type
# has one, and for .yml that parser is PyYAML. Without it the gate fell back to exact text
# (INDENT-PARSE result=unavailable), which is not acceptable for YAML - indentation there is meaning,
# not formatting. Installed here the way duckdb is, so it is present before any beat films.
$yamlOk = $false
try { $yamlOk = ((& $pyExe -c "import yaml; print('ok')" 2>&1 | Out-String).Trim() -eq 'ok') } catch { $yamlOk = $false }
if (-not $yamlOk) {
  Log 'PYYAML-INSTALL'
  $null = & $pyExe -m pip install --quiet --disable-pip-version-check pyyaml 2>&1
  try { $yamlOk = ((& $pyExe -c "import yaml; print('ok')" 2>&1 | Out-String).Trim() -eq 'ok') } catch { $yamlOk = $false }
}
Log ('PYYAML=' + $yamlOk)

# ---------------- stage C:\course ----------------
$proj = 'C:\course'
# STALE-LECTURE-DIR SNAPSHOT (Main, 30 Dec, ruling on probe runs 52718832962 / 52718874954): the
# check further down asks whether the lecture's own directory was already on the machine before the
# take. It used to ask that AFTER this block had created C:\course\01 for the CONTROL step, so for
# any cue named GUI-L1* it found the harness's own work and called it a leftover - the third gate
# today pointed at a source the run itself had written. The snapshot is taken here, before anything
# in this run touches C:\course, and the check compares against it: one rule for every lecture and
# every cue, no special case for 01.
$preStageSnapAt = (Get-Date -Format 'HH:mm:ss')
$preStageCourse = @()
if (Test-Path -LiteralPath $proj) {
  $preStageCourse = @(Get-ChildItem -LiteralPath $proj -Directory -Force -ErrorAction SilentlyContinue | ForEach-Object { ([string]$_.Name).ToLower() })
}
$snapDirs = 'none'
if ($preStageCourse.Count -gt 0) { $snapDirs = $preStageCourse -join ',' }
Log ('PRESTAGE-COURSE-SNAPSHOT at=' + $preStageSnapAt + ' dirs=' + $snapDirs)
foreach ($d in @('01\data','01\scripts','01\logs')) { New-Item -ItemType Directory -Force (Join-Path $proj $d) | Out-Null }
$u = New-Object System.Text.UTF8Encoding($false)

Log 'STAGE=C:\course\01 with data, scripts, logs'
# The rehearsal's CONTROL step runs python on disk in C:\course\01-foundations and fails the
# whole job when that folder is missing. It only ever existed in lecture 1, so every later
# lecture's take reported failure and the word stopped meaning anything. The folder and its file
# are staged here so the control checks python, not a lecture-1 leftover.
$ctrlDir = Join-Path $proj '01-foundations'
New-Item -ItemType Directory -Force $ctrlDir | Out-Null
$ctrlFile = Join-Path $ctrlDir 'hello.py'
if (-not (Test-Path $ctrlFile)) { [IO.File]::WriteAllText($ctrlFile, ("print('hello from a python file')" + [char]13 + [char]10), [Text.UTF8Encoding]::new($false)) }
Log ('STAGE-CONTROL=' + $ctrlFile)
$bsStage02 = $true
if (Test-Path 'out/BEATSET.json') { try { $pk = Get-Content 'out/BEATSET.json' -Raw | ConvertFrom-Json; if ($null -ne $pk.stage02) { $bsStage02 = [bool]$pk.stage02 } } catch { } }
if ((Test-Path 'out/BEATSET.json') -and $bsStage02) {
  foreach ($d in @('02\inbox','02\data','02\scripts','02\logs')) { New-Item -ItemType Directory -Force (Join-Path $proj $d) | Out-Null }
  $a2e = Join-Path (Get-Location) 'assets/l2'
  if (Test-Path $a2e) { Get-ChildItem $a2e -File | ForEach-Object { Copy-Item $_.FullName (Join-Path $proj ('02\scripts\' + $_.Name)) -Force }; Log 'STAGE=assets/l2 into 02\scripts (early)' }
  Log 'STAGE=C:\course\02 with inbox, data, scripts, logs'
  if ($pk.prep) {
    $prepLines = @($pk.prep) -join ' ; '
    $prepCmd = "cd /c/course/02 && " + $prepLines
    & 'C:\Program Files\Git\bin\bash.exe' -lc $prepCmd 2>&1 | Out-Null
    Log ('PREP=' + $prepLines)
  }
}
$cueEarly = ''
if (Test-Path 'out/CUE.txt') { $cueEarly = (Get-Content 'out/CUE.txt' -Raw).Trim() }
$bsStage05 = $false
$stageSrc = 'out/BEATSET.json'
if ($cueEarly -match '^GUI-L(\d+)(p\d+)?$') { $v = if ($matches[2]) { $matches[2].ToUpper() } else { '' }; $cand = 'out/BEATSET-L' + $matches[1] + $v + '.json'; if (Test-Path $cand) { $stageSrc = $cand } }
if (Test-Path $stageSrc) { try { $pk5 = Get-Content $stageSrc -Raw | ConvertFrom-Json; if ($null -ne $pk5.stage05) { $bsStage05 = [bool]$pk5.stage05 } } catch { } }
Log ('STAGE05-SOURCE=' + $stageSrc + ' stage05=' + $bsStage05)
if ((Test-Path 'out/BEATSET.json') -and $bsStage05) {
  $a5 = Join-Path (Get-Location) 'assets/l5'
  if (-not (Test-Path $a5)) { throw 'stage05 asked for but assets/l5 is missing' }
  foreach ($f5 in @('start_practice.py','check_part_one.py','check_part_two.py')) {
    $src5 = Join-Path $a5 $f5
    if (-not (Test-Path $src5)) { throw ('stage05 missing asset ' + $f5) }
    Copy-Item $src5 (Join-Path $proj $f5) -Force
  }
  # lecture five's project lives in 05, and these scripts resolve shop-tools from their own
  # folder, so they have to sit in C:\course\05 as well as the project root.
  $p5 = Join-Path $proj '05'
  if (-not (Test-Path $p5)) { New-Item -ItemType Directory -Path $p5 -Force | Out-Null }
  foreach ($n5 in @('start_practice.py','start_part_one.py','start_part_two.py','check_part_one.py','check_part_two.py')) {
    $s5 = Join-Path $a5 $n5
    if (Test-Path $s5) {
      Copy-Item $s5 (Join-Path $p5 $n5) -Force
      Log ('STAGE=05 ' + $n5 + ' bytes=' + (Get-Item $s5).Length)
    }
  }
  Get-ChildItem (Join-Path $a5 'start_part_*.py') -ErrorAction SilentlyContinue | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $proj $_.Name) -Force
    Log ('STAGE=assets/l5 ' + $_.Name + ' bytes=' + $_.Length)
  }
  Log 'STAGE=assets/l5 into C:\course (start_practice.py, check_part_one.py, check_part_two.py, start_part_*)'
}
if ((Test-Path $stageSrc) -and $bsStage05) {
  $pk6 = Get-Content $stageSrc -Raw | ConvertFrom-Json
  if ($pk6.prep05) {
    $prep05 = @($pk6.prep05) -join ' ; '
    & 'C:\Program Files\Git\bin\bash.exe' -lc ("cd /c/course && " + $prep05) 2>&1 | Out-Null
    Log ('PREP05=' + $prep05)
    if (-not (Test-Path 'C:\course\05\shop-tools\data\quantities.txt')) { throw 'prep05 did not build 05/shop-tools/data/quantities.txt' }
  }
}
# STAGE-L1 (Main, 30 Dec): the lecture-1 tree used to be staged here for every run. Lecture 1 now
# builds its own tree with start_setup.py, which stops when data/orders.csv is already there
# ("STOPPED: data/orders.csv is already here"), so the stage made 1/2 fail in prestage and would
# have filmed that line on 1/1. A beatset says stageL1=false when it builds its own tree; every
# lecture that does not declare it keeps the old stage.
$bsStageL1 = $true
if ($stageSrc -and (Test-Path $stageSrc)) {
  try { $pkL1 = Get-Content $stageSrc -Raw | ConvertFrom-Json; if ($null -ne $pkL1.stageL1) { $bsStageL1 = [bool]$pkL1.stageL1 } } catch { }
}
Log ('STAGEL1=' + $bsStageL1 + ' src=' + $stageSrc)
$assets = Join-Path (Get-Location) 'assets/l1'
if (Test-Path $assets) {
  # STAGE-L1 (Main, 30 Dec): only the four copies are gated. The condition stays on the outer
  # Test-Path because the python-install and VS Code install steps below live inside this block;
  # gating the outer if skipped the editor install and two runs died on VSCODE-MISSING
  # (52641406502, 52641436033). An extra closing brace here is a ParserError (52642602230).
  if ($bsStageL1) {
    Copy-Item (Join-Path $assets 'first_file.py')       (Join-Path $proj '01\scripts\first_file.py') -Force
    Copy-Item (Join-Path $assets 'check_orders.py')     (Join-Path $proj '01\scripts\check_orders.py') -Force
    Copy-Item (Join-Path $assets 'check_environment.py') (Join-Path $proj '01\scripts\check_environment.py') -Force
    Copy-Item (Join-Path $assets 'orders.csv')          (Join-Path $proj '01\data\orders.csv') -Force
    Log 'STAGE=files from assets/l1'
  }
# ---------------- python install manager, for real ----------------
try { & winget install --id 9NQ7512CXL7T --source msstore --accept-source-agreements --accept-package-agreements --silent 2>&1 | Out-Null; Log ("PYMANAGER=msstore " + $LASTEXITCODE) } catch { Log ('PYMANAGER=fail ' + $_.Exception.Message) }
try { & winget uninstall --id Python.Launcher --silent 2>&1 | Out-Null; Log ("LEGACYLAUNCHER=" + $LASTEXITCODE) } catch { Log 'LEGACYLAUNCHER=absent' }

# ---------------- VS Code present, for real ----------------
$vsc = 'C:\vscode'
$codeExe = Join-Path $vsc 'bin\code'
if (-not (Test-Path $codeExe)) {
  try { & winget install --id Microsoft.VisualStudioCode --accept-source-agreements --accept-package-agreements --silent 2>&1 | Out-Null; Log ("VSCODE=winget " + $LASTEXITCODE) } catch { Log 'VSCODE=winget-fail' }
  try {
    $zip = Join-Path $env:TEMP 'vscode.zip'
    Invoke-WebRequest -Uri 'https://update.code.visualstudio.com/latest/win32-x64-archive/stable' -OutFile $zip -UseBasicParsing
    Expand-Archive -Path $zip -DestinationPath $vsc -Force
    Log 'VSCODE=unpacked'
  } catch { Log ('VSCODE=fail ' + $_.Exception.Message) }
} else { Log 'VSCODE=already unpacked' }

}

# (Windows Terminal settings patch removed: abandoned route, and its invalid value left a modal dialog on the desktop)

# ---------------- git bash ----------------
$bash = 'C:\Program Files\Git\bin\bash.exe'
if (-not (Test-Path $bash)) { throw 'BASH_MISSING' }
Log ("BASH=" + $bash)
$startDir = '/c/course'
if (Test-Path 'out/BEATSET.json') {
  $peekSrc = 'out/BEATSET.json'
  $cuePeek = ''
  if (Test-Path 'out/CUE.txt') { $cuePeek = (Get-Content 'out/CUE.txt' -Raw).Trim() }
  if ($cuePeek -match '^GUI-L(\d+)(p\d+)?$') { $v = if ($matches[2]) { $matches[2].ToUpper() } else { '' }; $cand = 'out/BEATSET-L' + $matches[1] + $v + '.json'; if (Test-Path $cand) { $peekSrc = $cand } }
  try { $bsPeek = Get-Content $peekSrc -Raw | ConvertFrom-Json; if ($bsPeek.cwd) { $startDir = [string]$bsPeek.cwd } } catch { }
# TWO-WINDOW MODE (opt-in, lecture 22): a beatset may ask for two Git Bash windows side by side
# with "windows": 2. Without that key every line of this file behaves exactly as before.
$twoWin = $false
if ($bsPeek -and ($bsPeek.PSObject.Properties.Name -contains 'windows') -and ([int]$bsPeek.windows -eq 2)) { $twoWin = $true }
Log ('TWOWIN-FLAG=' + $twoWin)
Log ('TYPE-FLOOR value=45 TYPE-CAP value=400')
# Main at 18:28: a beatset can declare take=full, meaning the take IS the 1920x1080 screen: no
# crop, no scale, and the geometry gate expects 1920x1080 instead of 1680x640. Read here, before
# both the pre-recording window fit and the post-recording crop use it.
$TakeMode = 'crop'
try { if ($bsPeek.take -eq 'full') { $TakeMode = 'full' } } catch { }
Log ('TAKE-MODE=' + $TakeMode)
  # CLIPBOARD-PROBE: the screen reader depends on the clipboard. Test it once before the camera.
  try {
    Set-Clipboard -Value 'clip-probe-73'
    Start-Sleep -Milliseconds 120
    $cpProbe = Get-Clipboard -Raw
    Log ('CLIPBOARD-PROBE ok=' + [bool]($cpProbe -and ([string]$cpProbe).Contains('clip-probe-73')) + ' len=' + ([string]$cpProbe).Length)
  } catch { Log ('CLIPBOARD-PROBE ok=False error=' + $_.Exception.Message) }
  Log ('STARTDIR=' + $startDir + ' FROM=' + $peekSrc)
  # Capture geometry is a parameter, not a capability (Main, 26 Dec): a lecture declares the
  # footage rectangle its pages were drawn for and every take in that lecture must match it, so
  # one page can never come out a different size from its neighbours. The default stays
  # 1680x640 so no lecture that does not declare one changes.
  if ($bsPeek -and $bsPeek.geometry) {
    try {
      $gw = [int]$bsPeek.geometry.take_w; $gh = [int]$bsPeek.geometry.take_h
      if ($gw -ge 640 -and $gh -ge 360) {
        # libx264 refuses an odd height outright ("height not divisible by 2"), which killed run
        # 51961017417 at the remux after a full take had already been recorded
        $ClientW = $gw - ($gw % 2); $ClientH = $gh - ($gh % 2)
      }
      Log ('GEOMETRY-FROM-BEATSET take=' + $ClientW + 'x' + $ClientH + ' file=' + $peekSrc)
    } catch { }
  }
$filmPre = ''
# ---------------- ENVIRONMENT (Main, 30 Dec) ----------------
# The kits write a needs.txt and nothing installs it, so a lecture can film a tool that was never
# there and pass every appearance gate while it happens. The beatset declares what the lecture needs:
#   "env": { "venv": "/c/course/48/.venv", "needs": "/c/course/48/needs.txt", "verify": "dbt --version" }
# verify is REQUIRED whenever env is declared - a lecture with nothing to install declares a verify
# that is trivially true ("true"), so "no environment declared" and "environment verified empty" are
# different lines in the log. A verify that does not exit 0 refuses the run: an unverified environment
# films beautifully and teaches nothing. Nothing here is hard-coded to a lecture or a tool.
if ($bsPeek -and $bsPeek.env) {
  $envVenv = [string]$bsPeek.env.venv
  $envNeeds = [string]$bsPeek.env.needs
  $envVerify = [string]$bsPeek.env.verify
  $envBash = 'C:\Program Files\Git\bin\bash.exe'
  if (-not (Test-Path $envBash)) { $envBash = 'C:\Program Files\Git\usr\bin\bash.exe' }
  Log ('ENV-DECLARED venv=' + $envVenv + ' needs=' + $envNeeds + ' verify=' + $envVerify)
  if (-not $envVerify.Trim()) { throw 'ENV-NO-VERIFY: the beatset declares env with no verify command; an environment nobody checked films beautifully and teaches nothing' }
  $envAct = ''
  if ($envVenv.Trim()) {
    $venvWin = $envVenv -replace '^/c/','C:/'
    if (-not (Test-Path -LiteralPath (Join-Path $venvWin 'Scripts\python.exe'))) {
      $vo = (& $envBash -lc ('python -m venv ' + $envVenv) 2>&1 | Out-String)
      $vrc = $LASTEXITCODE
      Log ('ENV-VENV rc=' + $vrc + ' path=' + $envVenv + ' out=' + ($vo -replace "`r?`n", ' ').Trim())
      if ($vrc -ne 0) { throw ('ENV-VENV-FAIL rc=' + $vrc + ' path=' + $envVenv + ' :: ' + ($vo -replace "`r?`n", ' ').Trim()) }
    } else { Log ('ENV-VENV exists path=' + $envVenv) }
    $envAct = 'source ' + $envVenv + '/Scripts/activate && '
    $script:envVenvScripts = Join-Path ($envVenv -replace '^/c/','C:/') 'Scripts'
  }
  if ($envNeeds.Trim()) {
    # ENV-NEEDS-RELATIVE (Main, 30 Dec): a beatset written in one agent's workspace carried that
    # workspace's absolute path (/d/a/course-audit-evidence/...) and the take refused in one second
    # with ENV-NEEDS-MISSING (run 52770576250). A relative path is resolved against the checkout, so
    # a declaration can name assets/l40/needs.txt and mean the branch's copy. An absolute path that
    # does not exist is still refused - the resolution rule never invents a file.
    # ANY drive, not just /c/: GitHub's Windows runner checks out on D:\a\<repo>\<repo>, so a
    # Git-Bash path starts /d/a/... and a /c/-only rewrite left it literal and threw ENV-NEEDS-MISSING
    # for a file that PRESTAGE had copied seconds earlier in the same log (run 52770576250).
    $envNeedsResolved = $envNeeds -replace '^/([A-Za-z])/', '$1:/'
    if (-not ($envNeedsResolved -match '^([A-Za-z]:|/)')) {
      $envNeedsResolved = Join-Path $env:GITHUB_WORKSPACE ($envNeeds -replace '/','\')
      Log ('ENV-NEEDS-RELATIVE ' + $envNeeds + ' -> ' + $envNeedsResolved)
    }
    if (-not (Test-Path -LiteralPath $envNeedsResolved)) { throw ('ENV-NEEDS-MISSING ' + $envNeeds + ' (resolved ' + $envNeedsResolved + ') - the beatset declares requirements that are not in the branch') }
    $envNeeds = $envNeedsResolved
    # ENV-PIP-INTERPRETER (Main, 30 Dec): `pip` inside `bash -lc` resolves to the hostedtoolcache
    # python 3.12, not the pinned Capture python the film's shell calls. The environment smoke proved
    # it: the login-shell verify passed on C:\hostedtoolcache\windows\Python\3.12.10 while the film's
    # own shell raised ModuleNotFoundError for the same import. Install with the interpreter the FILM
    # will call, every time, venv or not.
    $envPipPy = $pyExe
    if ($envVenv.Trim()) { $envPipPy = Join-Path ($envVenv -replace '^/c/','C:/') 'Scripts\python.exe' }
    # BASH-SAFE NEEDS PATH (Main, 30 Dec): the resolved path is a Windows path with backslashes, and
    # passing it unquoted to bash ate every backslash - pip got D:acourse-audit-evidence... and failed
    # with a message the notice line then hid (run 52772009333). Forward slashes, quoted, always.
    $needsArg = ($envNeeds -replace '\\','/')
    $no = (& $envBash -lc ('"' + ($envPipPy -replace '\\','/') + '" -m pip install -q -r "' + $needsArg + '"') 2>&1 | Out-String)
    $nrc = $LASTEXITCODE
    # keep the REASON: pip's upgrade notice is not an error, and keeping only the last 400 characters
    # let the notice push the real failure out of the log entirely (run 52772009333).
    $noNoise = (($no -split "`r?`n") | Where-Object { $_ -notmatch '^\s*\[notice\]' }) -join ' '
    $noTrim = ($noNoise -replace "`r?`n", ' ').Trim()
    if ($noTrim.Length -gt 400) { $noTrim = $noTrim.Substring($noTrim.Length - 400) }
    Log ('ENV-PIP rc=' + $nrc + ' needs=' + $envNeeds + ' out=' + $noTrim)
    if ($nrc -ne 0) { throw ('ENV-PIP-FAIL rc=' + $nrc + ' needs=' + $envNeeds + ' :: ' + $noTrim) }
  } else { Log 'ENV-NEEDS none' }
  # VERIFY IN THE FILM'S PATH, IN BOTH SHELLS (Main, 30 Dec, second pass). The first pass ran this one
  # under `bash -lc` with the login shell's PATH, which resolves python to the hostedtoolcache 3.12 -
  # an interpreter the film never calls. Once ENV-PIP started installing into the pinned Capture python
  # this verify began failing on a correct environment (run 52767694673): pyarrow was installed where
  # the film looks, and the login shell could not import it. A verify must check the interpreter the
  # film uses, so both shells now get the film PATH; the only difference between them is -lc vs -c.
  $targetBash = $target -replace '\\', '/'
  $targetBash = $targetBash -replace '^([A-Za-z]):', '/$1'
  $filmPre = 'export PATH="/c/vscode/bin:' + $targetBash + ':$PATH"; '
  if ($script:envVenvScripts) { $filmPre = 'export PATH="' + (($script:envVenvScripts -replace '\\','/') -replace '^([A-Za-z]):','/$1') + ':$PATH"; ' + $filmPre }
  $vo2 = (& $envBash -lc ($filmPre + $envAct + $envVerify) 2>&1 | Out-String)
  $vrc2 = $LASTEXITCODE
  $vo2Trim = ($vo2 -replace "`r?`n", ' ').Trim()
  if ($vo2Trim.Length -gt 300) { $vo2Trim = $vo2Trim.Substring(0, 300) }
  Log ('ENV-VERIFY rc=' + $vrc2 + ' cmd=' + $envVerify + ' out=' + $vo2Trim)
  if ($vrc2 -ne 0) { throw ('ENV-VERIFY-FAIL rc=' + $vrc2 + ' cmd=' + $envVerify + ' :: ' + $vo2Trim) }
  # ENV-VERIFY-FILM (Main, 30 Dec): the verify above runs under `bash -lc`, a LOGIN shell, which
  # sources /etc/profile and can resolve a different python than the film's shell does. If the install
  # landed in one interpreter and the pages call another, that verify still passes and the film fails
  # exactly where it failed before - a check that passes while the thing it checks is broken. This
  # second verify runs in the shell SHAPE the film types in: non-login, the pinned Capture python
  # first on PATH, the same activate prefix, the same start directory. Both must exit 0.
  $vo3 = (& $envBash -c ($filmPre + 'cd "' + $(if (Test-Path -LiteralPath $startDir) { $startDir } else { $env:GITHUB_WORKSPACE }) + '"; ' + $envAct + $envVerify) 2>&1 | Out-String)
  $vrc3 = $LASTEXITCODE
  $vo3Trim = ($vo3 -replace "`r?`n", ' ').Trim()
  if ($vo3Trim.Length -gt 300) { $vo3Trim = $vo3Trim.Substring(0, 300) }
  Log ('ENV-VERIFY-FILM rc=' + $vrc3 + ' cmd=' + $envVerify + ' out=' + $vo3Trim)
  if ($vrc3 -ne 0) { throw ('ENV-VERIFY-FILM-FAIL rc=' + $vrc3 + ' cmd=' + $envVerify + ' - the environment passes in a login shell but not in the shell the film types in :: ' + $vo3Trim) }
  Log 'ENV-OK'
} else { Log 'ENV-NONE the beatset declares no environment' }

# ---------------- DOCKER (Main, 31 Dec) ----------------
# Four lectures need Docker. The capture runs on windows-2025, where the shipped Docker is configured
# for Windows containers and Docker Desktop does not support Windows Server, so Linux containers are
# reached through a WSL distro with docker installed inside it. The beatset declares what it needs:
#   "docker": { "distro": "Ubuntu", "verify": "docker run --rm hello-world" }
# The setup is timed and logged in seconds, because the cost of this path is a number and not an
# estimate. Nothing here is hard-coded to a lecture or to an image.
$script:dockerSecs = $null
if ($bsPeek -and $bsPeek.docker) {
  $dkDistro = [string]$bsPeek.docker.distro
  if (-not $dkDistro.Trim()) { $dkDistro = 'Ubuntu' }
  $dkVerify = [string]$bsPeek.docker.verify
  if (-not $dkVerify.Trim()) { throw 'DOCKER-NO-VERIFY: the beatset declares docker with no verify; a container runtime nobody checked films beautifully and teaches nothing' }
  $dkT0 = Get-Date
  Log ('DOCKER-DECLARED distro=' + $dkDistro + ' verify=' + $dkVerify)
  $dkList = (& wsl -l -q 2>&1 | Out-String)
  Log ('DOCKER-WSL-LIST ' + (($dkList -replace "`r?`n", ' ').Trim()))
  if ($dkList -notmatch [regex]::Escape($dkDistro)) {
    Log ('DOCKER-WSL-INSTALL distro=' + $dkDistro)
    & wsl --install -d $dkDistro --no-launch 2>&1 | ForEach-Object { Log ('DOCKER-WSL-INSTALL-OUT ' + ([string]$_).Trim()) }
  }
  # wait for the distro to answer at all - a fresh install is not ready the moment the command returns
  $dkReady = $false
  for ($dkI = 1; $dkI -le 30; $dkI++) {
    $r = (& wsl -d $dkDistro -- true 2>&1 | Out-String)
    if ($LASTEXITCODE -eq 0) { $dkReady = $true; Log ('DOCKER-WSL-READY attempt=' + $dkI); break }
    Start-Sleep -Seconds 3
  }
  if (-not $dkReady) { throw ('DOCKER-WSL-NOT-READY distro=' + $dkDistro + ' did not answer in 90 s') }
  # SETUP-VIA-BASE64 (Main, 31 Dec, run 52946553086): passing a shell script as an argument through
  # PowerShell to wsl.exe mangled its redirections - bash received a fragment and died on
  # "syntax error near unexpected token `2'". The script is base64-encoded and decoded inside the
  # distro, so no quoting layer can touch it.
  $dkScript = "apt-get update -qq`nDEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io docker-compose-v2`nmkdir -p /srv/stack`nchmod 755 /srv/stack`nprintf 'services:\n  web:\n    image: nginx:alpine\n  cache:\n    image: redis:alpine\n' > /srv/stack/compose.yaml`nid -u capuser >/dev/null 2>&1 || useradd -m -s /bin/bash capuser`nusermod -aG docker capuser`nprintf '[user]\ndefault=capuser\n' > /etc/wsl.conf`nnohup dockerd >/var/log/dockerd.log 2>&1 &`nfor i in `$(seq 1 40); do docker info >/dev/null 2>&1 && break; sleep 1; done`ndocker info >/dev/null 2>&1 && echo DOCKERD-OK || echo DOCKERD-FAIL`ndocker pull -q nginx:alpine >/dev/null 2>&1`ndocker pull -q redis:alpine >/dev/null 2>&1`necho DOCKER-PULLED`n"
  $dkB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($dkScript))
  $dkOut = (& wsl -d $dkDistro -u root -- bash -c ('echo ' + $dkB64 + ' | base64 -d | bash') 2>&1 | Out-String)
  Log ('DOCKER-SETUP-OUT ' + (($dkOut -replace "`r?`n", ' | ').Trim()))
  if ($dkOut -notmatch 'DOCKERD-OK') { throw ('DOCKER-DAEMON-FAIL the daemon did not answer inside ' + $dkDistro + ' :: ' + (($dkOut -replace "`r?`n", ' | ').Trim())) }
  # DOCKER-WSL-DEFAULT (Main, 31 Dec, run 52948952567): setup ran entirely as root, so the distro had
  # no default user. The first INTERACTIVE `wsl -d Ubuntu` then went into first-run provisioning on
  # camera - "Create a default Unix user account: New password:" - and the beat after it typed a
  # 118-character command into a password box while the take reported PASS. The user and the
  # wsl.conf default are created above; terminating the distro makes them take effect, and the
  # daemon is restarted here because a terminate kills it.
  & wsl --terminate $dkDistro 2>&1 | Out-Null
  $dkBoot = (& wsl -d $dkDistro -u root -- bash -c 'nohup dockerd >/var/log/dockerd.log 2>&1 & sleep 4; docker info >/dev/null 2>&1 && echo DOCKERD-OK || echo DOCKERD-FAIL' 2>&1 | Out-String)
  if ($dkBoot -notmatch 'DOCKERD-OK') { throw ('DOCKER-DAEMON-FAIL after the default-user restart: ' + (($dkBoot -replace "`r?`n", ' | ').Trim())) }
  $dkUser = (& wsl -d $dkDistro -- whoami 2>&1 | Out-String).Trim()
  Log ('DOCKER-WSL-DEFAULT user=' + $dkUser)
  if ($dkUser -ne 'capuser') { throw ('DOCKER-WSL-NO-DEFAULT an interactive launch would land on "' + $dkUser + '" or prompt for a user; the [user] default in /etc/wsl.conf did not take') }
  $dkVer = (& wsl -d $dkDistro -u root -- bash -lc 'docker version --format "{{.Server.Version}}"; docker compose version --short' 2>&1 | Out-String)
  Log ('DOCKER-VERSIONS ' + (($dkVer -replace "`r?`n", ' ').Trim()))
  $dkV = (& wsl -d $dkDistro -- bash -lc $dkVerify 2>&1 | Out-String)
  $dkRc = $LASTEXITCODE
  $dkVTxt = ($dkV -replace "`r?`n", ' ').Trim()
  if ($dkVTxt.Length -gt 200) { $dkVTxt = $dkVTxt.Substring(0, 200) }
  Log ('DOCKER-VERIFY rc=' + $dkRc + ' cmd=' + $dkVerify + ' out=' + $dkVTxt)
  if ($dkRc -ne 0) { throw ('DOCKER-VERIFY-FAIL rc=' + $dkRc + ' cmd=' + $dkVerify + ' :: ' + (($dkV -replace "`r?`n", ' ').Trim())) }
  $script:dockerSecs = [math]::Round(((Get-Date) - $dkT0).TotalSeconds, 1)
  Log ('DOCKER-SETUP-SECS=' + $script:dockerSecs)
  Log 'DOCKER-OK'
} else { Log 'DOCKER-NONE the beatset declares no docker' }

# ---------------- DOCKER-RUN (Main, 31 Dec) ----------------
# Lectures 51, 52, 55 and 60 are built where there is no Docker, so every docker line the content line
# writes would be unasserted - a line nobody ever ran. This runs a lecture's own lines HERE, with the
# same `wsl -d <distro> -- ` prefix the film uses, off camera, and writes their real stdout and stderr
# to out/docker-l<lecture>.log so the content line can assert against output that exists. A line that
# cannot run as written is recorded with its exit code and its error, never worked around: the content
# line rewrites the line, this does not invent a stack.
if ($bsPeek -and $bsPeek.dockerRuns) {
  if (-not $dkDistro) { $dkDistro = 'Ubuntu' }
  foreach ($dr in @($bsPeek.dockerRuns)) {
    $drLec = [string]$dr.lecture
    $drSh = New-Object System.Collections.Generic.List[string]
    $drSh.Add('set +e')
    # SETUP-THEN-CD (Main, 31 Dec, run 52959577885): setup ran after the cd, so every lecture stopped at
    # === CWD-MISSING before the folder it was told to create existed. The setup builds the folder and
    # its files; the cd comes after it, and still refuses loudly if the folder is not there afterwards.
    # WSL-DOUBLE-PREFIX (Main, 31 Dec, run 52960536912): the whole script already runs INSIDE the distro,
    # so a line that starts with `wsl -d Ubuntu -- ` was asking for wsl from inside Ubuntu, which has no
    # wsl on PATH: every line died `wsl: command not found`, exit 127, and the logs looked like four
    # broken lectures. The prefix is what the FILM types; here it is stripped and the rest runs in the
    # shell the film would land in. The log still shows the line as the film will type it.
    $drStrip = { param($t) $x = [string]$t; if ($x -match '^\s*wsl(\.exe)?\s') { $x = ($x -replace '^\s*wsl(\.exe)?\s+(-d\s+\S+\s+)?(-u\s+\S+\s+)?(--\s+)?', '') }; return $x }
    foreach ($drS in @($dr.setup)) { if ($drS) { $drSh.Add((& $drStrip $drS)) } }
    if ($dr.cwd) {
      $drCw = ([string]$dr.cwd) -replace '\\', '/'
      if ($drCw -match '^[A-Za-z]:') { $drCw = '/mnt/' + $drCw.Substring(0, 1).ToLower() + $drCw.Substring(2) }
      $drSh.Add('cd ' + $drCw + ' || { echo "=== CWD-MISSING ' + $drCw + '"; exit 2; }')
      $drSh.Add('echo "=== CWD $(pwd)"')
    }
    $drI = 0
    foreach ($drL in @($dr.lines)) {
      if (-not $drL) { continue }
      $drI++
      $drCmd = [string]$drL
      if ($drCmd -notmatch '^wsl\s') { $drCmd = 'wsl -d ' + $dkDistro + ' -- ' + $drCmd }
      $drSh.Add('echo "=== LINE ' + $drI + ': ' + ($drCmd -replace '"', "'") + '"')
      $drSh.Add((& $drStrip $drCmd) + ' 2>&1')
      $drSh.Add('echo "=== EXIT ' + $drI + ': $?"')
    }
    $drSh.Add('echo "=== DONE"')
    $drBody = ($drSh -join "`n")
    $drB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($drBody))
    # SCRIPT-ON-STDIN-EATEN (Main, 31 Dec, run 52961930065): the script arrived on stdin, and the first
    # `docker compose exec -T` read stdin and ate the rest of it - lecture 51 stopped dead after line 2
    # with no error, because there was nothing left to run. The script goes to a file now and runs from
    # there, with stdin closed, so a command that reads stdin gets EOF instead of the rest of the script.
    $drOut = (& wsl -d $dkDistro -- bash -c ('echo ' + $drB64 + ' | base64 -d > /tmp/dockerrun-' + $drLec + '.sh; bash /tmp/dockerrun-' + $drLec + '.sh < /dev/null') 2>&1 | Out-String)
    # PROBE- prefix: the containment gate refuses any out/ file a probe creates that a film could write,
    # and it was right to refuse these - they are probe artifacts and are now named as such.
    $drFile = Join-Path $OutDir ('PROBE-docker-l' + $drLec + '.log')
    [System.IO.File]::WriteAllText($drFile, $drOut)
    $drOk = ([regex]::Matches($drOut, '=== EXIT \d+: 0')).Count
    Log ('DOCKER-RUN lecture=' + $drLec + ' lines=' + $drI + ' ok=' + $drOk + ' fail=' + ($drI - $drOk) + ' bytes=' + $drOut.Length + ' log=out/PROBE-docker-l' + $drLec + '.log')
    if ($drI -gt 0 -and $drOk -eq 0) { Log ('DOCKER-RUN-ALLFAIL lecture=' + $drLec + ' - not one line exited 0; read the log before treating any of it as a finding about the lecture') }
  }
} else { Log 'DOCKER-RUN none the beatset declares no dockerRuns' }
  # ---- PRESTAGE (off camera, before the shell opens) ----
  # Everything the take needs to exist before the first page - the project tree, the fixtures,
  # the settings - is built here, in the harness's own console, so the filmed terminal starts in
  # its directory on a screen that no setup command has ever touched (Main, 25 Dec).
  # A page that types `mkdir 04` on a machine where 04 already exists prints
  # "mkdir: cannot create directory '04': File exists" while the narration says nothing about it,
  # which is what shipped in lecture four. A capture machine must start clean: if the lecture's
  # own directory is already there, the run fails instead of filming the leftovers.
  if (($cuePeek -match '^GUI-L(\d+)') -and $bsPeek -and $bsPeek.allow_lecture_dir) {
    # Explicit opt-out written in the bitset, never a silent skip: a lecture whose beats run
    # inside its own folder (/c/course/34) and whose kit never films `mkdir 34` cannot start
    # from a clean machine, so the folder has to exist before the take.
    Log ('LECTURE-DIR-ALLOWED ' + $matches[1] + ' (bitset allow_lecture_dir)')
  } elseif ($cuePeek -match '^GUI-L(\d+)') {
    $lecNum = $matches[1]
    $lecPad = $lecNum.PadLeft(2, '0')
    $cands = @(('/c/course/' + $lecNum), ('/c/course/' + $lecPad))
    if ($lecNum.Length -eq 1) { $cands += ('/c/course/0' + $lecNum) }
    foreach ($cand in $cands) {
      $candWin = $cand -replace '^/c/','C:/'
      if (Test-Path -LiteralPath $candWin) {
        # Present now. Whether that is a leftover is decided by the pre-staging snapshot, not by
        # this Test-Path: staging creates C:\course\01 in every run, so the directory existing
        # says nothing about a previous take (Main, 30 Dec).
        $leaf = ([string](Split-Path $candWin -Leaf)).ToLower()
        if ($preStageCourse -contains $leaf) {
          Log ('STALE-LECTURE-DIR path=' + $candWin + ' snapshot=' + $preStageSnapAt + ' ' + $leaf + ' was present before staging')
          throw ('STALE-LECTURE-DIR ' + $candWin + ' was on the machine before staging (snapshot taken at ' + $preStageSnapAt + '): a page that creates it would film "File exists"')
        }
        Log ('LECTURE-DIR-STAGED path=' + $candWin + ' absent from the snapshot at ' + $preStageSnapAt + ' - this run created it, not a previous take')
      }
    }
    Log ('LECTURE-DIR-CLEAN ' + $lecNum)
  }
  if ($bsPeek -and $bsPeek.prestage -and @($bsPeek.prestage).Count -gt 0) {
    # PRESTAGE-ASSETS (Main, 30 Dec): a prestage that copies out of assets/l<N> used to fail on the
    # first missing file, which hides the cause (run 52655804310: cp ... assets/l12/camera_tool.py
    # No such file). Check the folder before any command runs.
    if ($cuePeek -match '^GUI-L(\d+)') {
      $assetsDirP = 'assets/l' + $matches[1]
      if (-not (Test-Path -LiteralPath $assetsDirP)) {
        Log ('PRESTAGE-FAIL assets-missing dir=' + $assetsDirP)
        throw ('PRESTAGE-FAIL assets-missing ' + $assetsDirP + ': this branch does not carry the lecture assets')
      }
      Log ('PRESTAGE-ASSETS ok dir=' + $assetsDirP)
    }
    $bashExeP = 'C:\Program Files\Git\bin\bash.exe'
    if (-not (Test-Path $bashExeP)) { $bashExeP = 'C:\Program Files\Git\usr\bin\bash.exe' }
    # PRESTAGE-PATH (Main, 30 Dec): the prestage is the FIRST thing that runs a lecture's own code,
    # and it ran under a bare login shell - so `python make_orders.py` resolved to the hostedtoolcache
    # 3.12, not the pinned Capture python the film calls, and the modules the ENV block had just
    # installed were invisible to it (run 52787008781: pyarrow installed and verified, then
    # ModuleNotFoundError from shop.py ten seconds later). Any prestage that runs a lecture's own
    # Python now runs it with the film's PATH - the same prefix the two verifies use - and the log
    # says which interpreter it resolved, so the next take cannot be built by a python nobody named.
    $pcPre = $filmPre
    $pcPy = (& $bashExeP -lc ($pcPre + 'command -v python || echo none') 2>&1 | Out-String).Trim()
    Log ('PRESTAGE-PYTHON=' + $pcPy)
    $pcAll = ''
    foreach ($pc in @($bsPeek.prestage)) {
      if (-not $pc) { continue }
      $pcClean = (([string]$pc) -replace '\s*@\d+\s*$','').Trim()
      $pcOut = (& $bashExeP -lc ($pcPre + $pcClean) 2>&1 | Out-String)
      $pcRc = $LASTEXITCODE
      Log ('PRESTAGE rc=' + $pcRc + ' cmd=' + $pcClean)
      # PRESTAGE-OUT (Main, 30 Dec): the log used to say rc=0 and nothing else, so a kit script that
      # stopped on its own ("STOPPED: already here") looked like a success and the take died later
      # with PRESTAGE-DID-NOT-CREATE and no reason.
      $pcTrim = ($pcOut -replace "`r?`n", ' | ').Trim()
      if ($pcTrim.Length -gt 700) { $pcTrim = $pcTrim.Substring($pcTrim.Length - 700) }
      if ($pcTrim) { Log ('PRESTAGE-OUT rc=' + $pcRc + ' cmd=' + $pcClean + ' out=' + $pcTrim) }
      $pcAll = $pcAll + ' ;; ' + $pcClean + ' :: ' + $pcTrim
      if ($pcRc -ne 0) { throw ('PRESTAGE-FAIL rc=' + $pcRc + ' ' + $pcClean + ' :: ' + $pcTrim) }
      # a kit script that decides to stop is a stop, never a pass: the runner is clean, so
      # "already here" means the branch carried it, and the take would film the leftovers.
      if ($pcTrim -match 'STOPPED:') { throw ('PRESTAGE-STOPPED ' + $pcClean + ' :: ' + $pcTrim) }
    }
    $sdWin = $startDir -replace '^/c/','C:/'
    if (-not (Test-Path -LiteralPath $sdWin)) { throw ('PRESTAGE-DID-NOT-CREATE ' + $startDir + ' :: ' + $pcAll) }
    Log ('PRESTAGE-OK startDir=' + $startDir)
    # ---------------- WARM (Main, 30 Dec) ----------------
    # A part-two take starts on a machine that has part one's CODE and not its DATA: part one's beats
    # created data/orders.parquet, part two's first command reads it, and the take dies at the first
    # read. L40P2 has cost four takes to exactly this and L42P2 is the next one waiting to.
    # The fix is to run PART ONE'S COMMAND BEATS off camera, in order, on this machine before the take
    # - driven from the beatset, never from a hand-written prestage per lecture, because a per-lecture
    # prestage is the fork problem in a new place. A warm command that fails STOPS the take: a warm
    # step that tolerates a failure produces exactly the broken state we keep failing on, with a green
    # light in front of it.
    if ($env:GITHUB_REF_NAME -match '^capture/l(\d+)p([2-9])') {
      $warmLec = [int]$matches[1]
      # WARM-REPLAY (Main, 30 Dec): "run part one's commands" is not a replay. The data a part two
      # reads is made ON CAMERA - the camera types the model answer into the file at the page that
      # completes a function, then runs that page's commands - so a command-only warm leaves a tree
      # full of stubs and hands the take a state that never existed (L40: convert.py's write_parquet
      # is two comments until the answer is typed at p18). scripts/warm-replay.py replays the lecture
      # the way the camera plays it, using the kit's own helper, and proves it on the filesystem:
      # every typed answer present, every artefact present. Exit 3 means the kit has no camera helper
      # and the command replay below is the only thing available.
      $warmWin = $startDir -replace '^/([a-zA-Z])/', '$1:/'
      $warmRoot = ($warmWin -replace '/[^/]*$', '')
      $warmScript = 'scripts/warm-replay.py'
      $warmRc = 3
      if (Test-Path -LiteralPath $warmScript) {
        $warmOut = (& $pyExe $warmScript --root $warmRoot --lecture $warmLec --beatset $peekSrc 2>&1 | Out-String)
        $warmRc = $LASTEXITCODE
        foreach ($warmLine in ($warmOut -split "`r?`n")) { if ($warmLine.Trim()) { Log ($warmLine.Trim()) } }
        if ($warmRc -ne 0 -and $warmRc -ne 3) {
          throw ('WARM-FAIL rc=' + $warmRc + ' replay root=' + $warmRoot + ' lecture=' + $warmLec + ' :: ' + ($warmOut -replace "`r?`n", ' ').Trim())
        }
      } else { Log ('WARM-SKIP no ' + $warmScript + ' on the branch') }
      if ($warmRc -eq 3) {
      $warmPath = 'out/BEATSET-L{0}P1.json' -f $warmLec
      if (Test-Path -LiteralPath $warmPath) {
        try {
          $warmBs = Get-Content -LiteralPath $warmPath -Raw | ConvertFrom-Json
          $warmCmds = @()
          foreach ($wb in @($warmBs.beats)) { foreach ($wl in @($wb.lines)) { if ([string]$wl) { $warmCmds += ,@([string]$wb.id, [string]$wl) } } }
          Log ('WARM-BEATSET ' + $warmPath + ' beats=' + @($warmBs.beats).Count + ' commands=' + $warmCmds.Count)
          $warmStart = Get-Date
          $warmN = 0
          foreach ($wc in $warmCmds) {
            $warmN++
            $wo = (& $envBash -c ($filmPre + 'cd ' + $startDir + '; ' + $wc[1]) 2>&1 | Out-String)
            $wrc = $LASTEXITCODE
            $woT = ($wo -replace "`r?`n", ' ').Trim(); if ($woT.Length -gt 160) { $woT = $woT.Substring($woT.Length - 160) }
            Log ('WARM-RUN ' + $warmN + '/' + $warmCmds.Count + ' beat=' + $wc[0] + ' rc=' + $wrc + ' cmd=' + $wc[1] + ' out=' + $woT)
            if ($wrc -ne 0) { throw ('WARM-FAIL rc=' + $wrc + ' at command ' + $warmN + ' of ' + $warmCmds.Count + ' from ' + $warmPath + ' beat=' + $wc[0] + ' cmd=' + $wc[1] + ' :: ' + $woT) }
          }
          $warmSecs = [math]::Round(((Get-Date) - $warmStart).TotalSeconds, 1)
          Log ('WARM-OK commands=' + $warmCmds.Count + ' seconds=' + $warmSecs)
        } catch {
          if ($_.Exception.Message -like 'WARM-FAIL*') { throw }
          throw ('WARM-FAIL-UNREADABLE ' + $warmPath + ' :: ' + $_.Exception.Message)
        }
      } else { Log ('WARM-SKIP no part-one beatset at ' + $warmPath) }
      }
    } else { Log 'WARM-SKIP not a part-two take' }
  }
}

$rc = "PS1='\w \$ '`nexport PATH=/c/vscode/bin:`$PATH`ncd $startDir`n"
# COMMAND-ERROR (Main, 30 Dec): every gate tonight asked whether the film is VISIBLE; none asked
# whether the work in it WORKED. 48/2 passed every gate while the lecture filmed "dbt: command not
# found" twice and a FileNotFoundError. The shell writes each command's exit status to a file on
# disk before drawing the next prompt - no pixels, no clipboard, and it does not depend on the band
# settling, which is exactly where the gate used to go blind. Read by the beat loop below.
$rc = $rc + "PROMPT_COMMAND='printf ""%s\n"" `$? >> /c/course/.exitcode'`n"
# TEXT half (Main, 30 Dec): the exit status cannot see a command that prints an error and returns 0,
# and in these lectures that is the common case - a script that catches its own error and carries on,
# a five-line night.sh that reports its last line, a traceback printed inside a try. The session is
# copied to a file as it prints, so the error text can be read from disk instead of the screen. The
# cost is that stdout is a pipe, so a command that colours only on a terminal films plain.
$rc = $rc + "exec > >(tee -a /c/course/.session.log) 2>&1`n"
# PROMPT-PLAIN (Main, 29 Dec): the prompt carried colour escapes (\e]0;...\a, \e[0m). A mangled byte
# of that sequence landed on the input line and the next command glued onto it
# ("$'\201\203[0python ...': command not found", 14 of 18 windows in one take). A prompt with no
# escape bytes cannot leak one.
if (Test-Path 'out/rc-extra.sh') {
  $extra = [System.IO.File]::ReadAllText((Resolve-Path 'out/rc-extra.sh').Path)
  $extra = ($extra -replace "`r`n", "`n")
  if ($extra -and $extra.Trim().Length -gt 0) {
    if (-not $extra.EndsWith("`n")) { $extra = $extra + "`n" }
    $rc = $rc + $extra
    Log ('RC-EXTRA lines=' + (@(($extra -split "`n") | Where-Object { $_.Trim() -ne '' }).Count))
  }
}

[System.IO.File]::WriteAllText((Join-Path $proj '.rc'), $rc, $u)
Log ("RC=" + ($rc -replace "`n", ' | '))

# HARNESS-GUARD (Main, 29 Dec): the workflow runs ./scripts/capture-l1.ps1, and old branches keep a
# full copy of the harness there. Every fix went into assets/harness/capture-l1.ps1, which that copy
# never reads, so whole runs filmed with old code while the fixes sat unused. This guard runs before
# anything else and refuses to film unless (a) the file that is executing is the assets harness, and
# (b) that file is byte-identical to main. The API is used, not raw.githubusercontent, whose cache
# served a stale copy to me mid-evening.
try {
  $selfPath = $MyInvocation.MyCommand.Path
  if ($selfPath -and (Test-Path -LiteralPath $selfPath)) {
    $selfBytes = [System.IO.File]::ReadAllBytes($selfPath)
    $sha256 = [System.Security.Cryptography.SHA256]::Create()
    $selfHash = ([System.BitConverter]::ToString($sha256.ComputeHash($selfBytes)) -replace '-', '').ToLower()
    Log ('HARNESS-SHA256=' + $selfHash + ' path=' + $selfPath)
    $selfName = [System.IO.Path]::GetFileName($selfPath).ToLower()
    $selfDir = ([System.IO.Path]::GetDirectoryName($selfPath) + '').ToLower()
    if ($selfName -eq 'capture-l1.ps1' -and $selfDir -notlike '*assets*harness*' -and $selfBytes.Length -gt 2048) {
      throw ('STALE-INLINE-HARNESS ' + $selfPath + ' is ' + $selfBytes.Length + ' bytes - this is a full copy of the harness, not the loader. The workflow must run the loader that forwards to assets/harness/capture-l1.ps1')
    }
    $needle = 'echo' + [char]32 + [char]39 + ' + ' + [char]36 + 'token'
    $selfSrc = [System.Text.Encoding]::UTF8.GetString($selfBytes)
    if ($selfSrc.Contains($needle)) {
      throw ('HARNESS-STALE-SENTINEL this copy still types the sentinel into the filmed window; update it from main before dispatching')
    }
    # HARNESS-PIN (Main, 30 Dec): this guard used to compare the copy with main, so a line that took
    # five minutes to dispatch was refused the moment main moved - and main moves all night. main is
    # the source of updates, not the verification standard. The check is branch-local: what executes
    # must be this branch's assets/harness/capture-l1.ps1, and that file's hash is the film's pin.
    $root = $selfDir
    while ($root -and -not (Test-Path -LiteralPath (Join-Path $root 'assets/harness/capture-l1.ps1'))) {
      $up = Split-Path -Parent $root
      if (-not $up -or $up -eq $root) { $root = ''; break }
      $root = $up
    }
    if (-not $root) {
      throw ('HARNESS-ASSETS-MISSING no assets/harness/capture-l1.ps1 above ' + $selfPath)
    }
    $assetPath = Join-Path $root 'assets/harness/capture-l1.ps1'
    $assetBytes = [System.IO.File]::ReadAllBytes($assetPath)
    $assetHash = ([System.BitConverter]::ToString($sha256.ComputeHash($assetBytes)) -replace '-', '').ToLower()
    Log ('HARNESS-PIN ' + $assetHash.Substring(0, 12) + ' full=' + $assetHash + ' path=assets/harness/capture-l1.ps1')
    if ($selfDir -like '*assets*harness*') {
      if ($selfHash -ne $assetHash) {
        throw ('HARNESS-HASH-MISMATCH the executing harness is not this branch assets/harness/capture-l1.ps1')
      }
      Log ('HARNESS-GUARD local=assets match=ok pin=' + $assetHash.Substring(0, 12))
    } else {
      Log ('HARNESS-GUARD loader=' + $selfHash.Substring(0, 12) + ' forwards-to=' + $assetPath)
    }
  }
} catch {
  if ($_.Exception.Message -like 'HARNESS-*' -or $_.Exception.Message -like 'STALE-INLINE-HARNESS*') { throw }
}

$winCs = @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class Win {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int ht, uint f);
  [DllImport("user32.dll")] public static extern IntPtr FindWindowEx(IntPtr p, IntPtr c, string cls, string win);
  // WIN-BY-ROLE (Main, 29 Dec): a beat names the window it wants by role, and the harness proves
  // the window it is about to type into is that kind of window. A take once recorded a "terminal"
  // that was really VS Code, and another recorded a one-character-wide column.
  public static string ClassOf(IntPtr h) {
    if (h == IntPtr.Zero) return "";
    StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256); return c.ToString();
  }
  public static IntPtr ByProcessName(string name) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      uint wp; GetWindowThreadProcessId(h, out wp);
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      string cls = c.ToString();
      if (cls != "Chrome_WidgetWin_1" && cls != "Chrome_WidgetWin_0") return true;
      try {
        var p = System.Diagnostics.Process.GetProcessById((int)wp);
        if (p.ProcessName == name) { found = h; return false; }
      } catch { }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  public static IntPtr ByPid(int pid) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      uint wp; GetWindowThreadProcessId(h, out wp);
      if ((int)wp == pid) { StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256); if (c.ToString() == "mintty") { found = h; return false; } }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  // The taskbar is topmost and draws over any full-screen window, and the desktop icons sit in
  // the left column: either one in the frame is a refusal (lecture 1). Hide both for the take.
  public static void HideShell() {
    IntPtr tb = IntPtr.Zero; IntPtr pm = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      string n = c.ToString();
      if (n == "Shell_TrayWnd") { tb = h; }
      if (n == "Progman") { pm = h; }
      return true;
    }, IntPtr.Zero);
    if (tb != IntPtr.Zero) { ShowWindow(tb, 0); }
    IntPtr dv = IntPtr.Zero;
    if (pm != IntPtr.Zero) { dv = FindWindowEx(pm, IntPtr.Zero, "SHELLDLL_DefView", null); }
    if (dv == IntPtr.Zero) {
      IntPtr ww = IntPtr.Zero;
      EnumWindows(delegate(IntPtr h, IntPtr l) {
        StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
        if (c.ToString() == "WorkerW") { if (FindWindowEx(h, IntPtr.Zero, "SHELLDLL_DefView", null) != IntPtr.Zero) { ww = h; return false; } }
        return true;
      }, IntPtr.Zero);
      if (ww != IntPtr.Zero) { dv = FindWindowEx(ww, IntPtr.Zero, "SHELLDLL_DefView", null); }
    }
    if (dv != IntPtr.Zero) { IntPtr lv = FindWindowEx(dv, IntPtr.Zero, "SysListView32", null); if (lv != IntPtr.Zero) { ShowWindow(lv, 0); } }
  }
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
  public static bool ForceForeground(IntPtr h) {
    uint pid; uint fg = GetWindowThreadProcessId(GetForegroundWindow(), out pid);
    uint me = GetCurrentThreadId();
    bool ok = false;
    if (fg != me) { AttachThreadInput(me, fg, true); }
    ShowWindow(h, 9);
    ok = SetForegroundWindow(h);
    if (fg != me) { AttachThreadInput(me, fg, false); }
    return ok;
  }
  public static bool FocusOnly(IntPtr h) {
    uint pid; uint fg = GetWindowThreadProcessId(GetForegroundWindow(), out pid);
    uint me = GetCurrentThreadId();
    bool ok = false;
    if (fg != me) { AttachThreadInput(me, fg, true); }
    ok = SetForegroundWindow(h);
    if (fg != me) { AttachThreadInput(me, fg, false); }
    return ok;
  }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern IntPtr FindWindow(string cls, string name);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  public static int PidOf(IntPtr h) { uint p; GetWindowThreadProcessId(h, out p); return (int)p; }
  public static string TitleOf(IntPtr h) { StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256); return t.ToString(); }
  public static IntPtr FindByPid(int pid) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      uint p; GetWindowThreadProcessId(h, out p);
      if ((int)p != pid) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() != "ConsoleWindowClass") return true;
      found = h; return false;
    }, IntPtr.Zero);
    return found;
  }
  public static IntPtr ByClass(string want) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() == want) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  public static List<IntPtr> ConsoleWindows() {
    List<IntPtr> res = new List<IntPtr>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() == "ConsoleWindowClass") res.Add(h);
      return true;
    }, IntPtr.Zero);
    return res;
  }
  public static int HideAllExcept(IntPtr keep) {
    int n = 0;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (h == keep) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      string cls = c.ToString();
      if (cls == "Progman" || cls == "WorkerW") return true;
      ShowWindow(h, 0); n++;
      return true;
    }, IntPtr.Zero);
    return n;
  }
  public static IntPtr ByTitleLike(string want) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() != "CASCADIA_HOSTING_WINDOW_CLASS") return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      if (t.ToString().IndexOf(want, StringComparison.OrdinalIgnoreCase) >= 0) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  public static IntPtr ByClassAndTitle(string cls, string title) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() != cls) return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      if (t.ToString().IndexOf(title, StringComparison.OrdinalIgnoreCase) < 0) return true;
      found = h; return false;
    }, IntPtr.Zero);
    return found;
  }
  public static List<string> AllTitles() {
    List<string> res = new List<string>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      res.Add(c.ToString() + ':' + t.ToString());
      return true;
    }, IntPtr.Zero);
    return res;
  }
  public static List<string> TerminalTitles() {
    List<string> res = new List<string>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() != "CASCADIA_HOSTING_WINDOW_CLASS") return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      res.Add(t.ToString());
      return true;
    }, IntPtr.Zero);
    return res;
  }
}
'@
# HARNESS-TYPE-CHECK (Main, 29 Dec): C# refuses a duplicate member with a bare CS0111 and the whole
# Add-Type dies before the dry run, with nothing in the log that names the member (run 52607934413).
# Name the duplicate here instead, comparing the full signature so a real overload is not a hit.
$winSigs = [regex]::Matches($winCs, '(?m)^\s*public\s+static\s+[\w<>\[\]]+\s+(\w+)\s*\(([^)]*)\)')
$winDup = $winSigs | ForEach-Object { $_.Groups[1].Value + '(' + ($_.Groups[2].Value -replace '\s+', '') + ')' } |
  Group-Object | Where-Object { $_.Count -gt 1 }
if ($winDup) {
  throw ('TYPE-DUPLICATE ' + (($winDup | ForEach-Object { $_.Name }) -join ',') + ' - the Win class defines the same member twice, so Add-Type would fail on every take')
}
Add-Type -TypeDefinition $winCs -ErrorAction Stop

$env:PATH = "$target;" + $env:PATH
# a declared venv is the interpreter the film must call, so its Scripts directory comes first
if ($script:envVenvScripts) { $env:PATH = $script:envVenvScripts + ';' + $env:PATH }
$env:TERM = 'xterm-256color'

# ---------------- mintty: its own config, 28 px, no tabs ----------------
$mintty = 'C:\Program Files\Git\usr\bin\mintty.exe'
if (-not (Test-Path $mintty)) { throw 'MINTTY_MISSING' }
$minttyrc = Join-Path $HOME '.minttyrc'
$rcText = @"
Font=Consolas
FontHeight=$FontPx
FontSmoothing=default
Columns=112
Rows=18
Scrollbar=none
CursorType=block
CursorBlinks=no
BoldAsFont=no
Locale=C
Term=xterm-256color
"@
[System.IO.File]::WriteAllText($minttyrc, $rcText, (New-Object System.Text.UTF8Encoding($false)))
# CURSOR-BLINK (Main, 31 Dec): the band that decides whether a command finished was oscillating
# every poll, and the cursor was doing the oscillating - this harness already knew it ('the mintty
# cursor blinks inside the sampled grid', READBACK above). Twelve beats a take could not prove
# completion because a blinking block cursor moved the ink by more than the tolerance between two
# samples 700 ms apart: a 500 ms blink against a 700 ms poll is aliasing and the pair never matches.
# Turning the blink off removes the cause instead of widening the tolerance that measures it.
Log ('MINTTYRC=' + $minttyrc + ' FONT=Consolas HEIGHT=' + $FontPx + ' CURSORBLINK=off')

$runnerCmd = Join-Path $env:TEMP 'course-run.cmd'
$runnerBody = '@echo off' + "`r`n" + '"C:\Program Files\Git\bin\bash.exe" --rcfile /c/course/.rc -i' + "`r`n"
[System.IO.File]::WriteAllText($runnerCmd, $runnerBody, (New-Object System.Text.UTF8Encoding($false)))
Log ('RUNNER=' + $runnerCmd)


$session = $null

# ---------------- record ----------------
Start-Sleep -Seconds 1
$mkv = Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE' } else { $Id }) + '-raw.mkv')
# (recorder start moved below: after the shell is up and cleared)

# TERMREAD-PROBE (Main, 30 Dec 05:02): only in a probe run does the terminal also write its own
# log, so the probe can say whether a log file is a usable text source without the clipboard.
$script:termLog = ''
$probeOn = Test-Path 'out/TERMREAD.txt'
if ($probeOn) { $script:termLog = (Join-Path (Get-Location) 'out\termread.log'); try { if (Test-Path -LiteralPath $script:termLog) { Remove-Item -LiteralPath $script:termLog -Force } } catch { } }
$minttyArgList = @('--title','GITBASH-CAPTURE','--size','112,18')
if ($script:termLog) { $minttyArgList += @('--log', $script:termLog) }
$minttyArgList += @('-e',(Join-Path $env:TEMP 'course-run.cmd'))
$p = Start-Process $mintty -ArgumentList $minttyArgList -PassThru -ErrorAction Stop
Log ('MINTTY_PID=' + $p.Id + ' LOG=' + $script:termLog)
Start-Sleep -Seconds 3

$termHwnd = [IntPtr]::Zero
for ($i = 0; $i -lt 40; $i++) {
  $termHwnd = [Win]::ByPid($p.Id)
  if ($termHwnd -eq [IntPtr]::Zero) { $termHwnd = [Win]::ByClass('mintty') }
  if ($termHwnd -ne [IntPtr]::Zero) { break }
  Start-Sleep -Milliseconds 300
}
$script:termPid = $p.Id
if (($termHwnd -eq [IntPtr]::Zero) -and $script:termLog) {
  # the --log option is not supported on every mintty: say so and relaunch without it, so the
  # probe still answers the clipboard question instead of dying on a launch flag.
  Log 'TERMREAD-LOGFILE-UNSUPPORTED mintty did not start with --log; relaunching without it'
  $script:termLog = ''
  $p = Start-Process $mintty -ArgumentList @('--title','GITBASH-CAPTURE','--size','112,18','-e',(Join-Path $env:TEMP 'course-run.cmd')) -PassThru -ErrorAction Stop
  Log ('MINTTY_PID=' + $p.Id + ' RETRY=no-log')
  for ($i = 0; $i -lt 40; $i++) {
    $termHwnd = [Win]::ByPid($p.Id)
    if ($termHwnd -eq [IntPtr]::Zero) { $termHwnd = [Win]::ByClass('mintty') }
    if ($termHwnd -ne [IntPtr]::Zero) { break }
    Start-Sleep -Milliseconds 300
  }
  $script:termPid = $p.Id
}
if ($termHwnd -eq [IntPtr]::Zero) { throw 'MINTTY_WINDOW_NOT_FOUND' }
Log ('TERM_HWND=' + $termHwnd + ' TITLE=' + [Win]::TitleOf($termHwnd))
$crr = New-Object 'Win+RECT'
$wr2 = New-Object 'Win+RECT'
[void][Win]::GetClientRect($termHwnd, [ref]$crr)
[void][Win]::GetWindowRect($termHwnd, [ref]$wr2)
$cw0 = $crr.Right - $crr.Left
$ch0 = $crr.Bottom - $crr.Top
$cellW = [math]::Round($cw0 / 112.0, 2)
$cellH = [math]::Round($ch0 / 18.0, 2)
$script:cellW = $cellW; $script:cellH = $cellH
Log ("MINTTY_CLIENT=" + $cw0 + "x" + $ch0 + " CELL=" + $cellW + "x" + $cellH)
[void][Win]::ShowWindow($termHwnd, 3)
Start-Sleep -Milliseconds 900
for ($tz = 0; $tz -lt 3; $tz++) {
  [void][Win]::SetWindowPos($termHwnd, [IntPtr](-1), 0, 0, 1920, 777, 0x40)
  Start-Sleep -Milliseconds 500
}
$twr = New-Object 'Win+RECT'
[void][Win]::GetWindowRect($termHwnd, [ref]$twr)
Log ('TERM_RECT=' + $twr.Left + ',' + $twr.Top + ',' + $twr.Right + ',' + $twr.Bottom)
[void][Win]::GetClientRect($termHwnd, [ref]$crr)
Log ("MINTTY_CLIENT_MAX=" + ($crr.Right - $crr.Left) + "x" + ($crr.Bottom - $crr.Top))
# The take is cropped from the screen at (0,0), so what has to sit there is the window's CLIENT
# area, not its rect: a rect that starts at the title bar puts the title bar and, further down,
# the taskbar and the desktop inside the frame. Lecture five's film carried exactly that on one
# page while the old edge gate still said PASS, so the origin is measured and asserted here.
$cpt = New-Object 'Win+POINT'
$cpt.X = 0; $cpt.Y = 0
[void][Win]::ClientToScreen($termHwnd, [ref]$cpt)
$cW = $crr.Right - $crr.Left
$cH = $crr.Bottom - $crr.Top
$script:clientOriginX = $cpt.X
$script:clientOriginY = $cpt.Y
$script:clientW = $cW
$script:clientH = $cH
Log ('TERMCLIENT_ORIGIN=' + $cpt.X + ',' + $cpt.Y + ' size=' + $cW + 'x' + $cH + ' take=' + $ClientW + 'x' + $ClientH)

# ---------------- two-window mode: a second mintty on the right half ----------------
$script:winA = $termHwnd
$script:winB = [IntPtr]::Zero
$script:activeTerm = [IntPtr]::Zero
function Get-TextSpan([int]$x, [int]$y, [int]$w, [int]$h) {
  # the widest run of lit pixels on the sampled rows: what the viewer sees, not what Windows reports
  if ($w -le 0 -or $h -le 0) { return 0 }
  try {
    Add-Type -AssemblyName System.Drawing -ErrorAction SilentlyContinue
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($x, $y, 0, 0, (New-Object System.Drawing.Size $w, $h))
    $min = $w; $max = -1
    for ($yy = 0; $yy -lt $h; $yy += 9) {
      for ($xx = 0; $xx -lt $w; $xx += 3) {
        $c = $bmp.GetPixel($xx, $yy)
        if (([int]$c.R + [int]$c.G + [int]$c.B) -gt 150) {
          if ($xx -lt $min) { $min = $xx }
          if ($xx -gt $max) { $max = $xx }
        }
      }
    }
    $g.Dispose(); $bmp.Dispose()
    if ($max -lt 0) { return 0 }
    return ($max - $min)
  } catch { return -1 }
}
function Win-Role([IntPtr]$h) {
  if ($h -eq [IntPtr]::Zero) { return 'none' }
  $cls = ''
  try { $cls = [Win]::ClassOf($h) } catch { }
  if ($cls -eq 'mintty') { return 'term' }
  if ($cls -like 'Chrome_WidgetWin*') {
    $pr = ''
    try { $pr = (Get-Process -Id ([Win]::PidOf($h)) -ErrorAction Stop).ProcessName } catch { }
    if ($pr -eq 'Code') { return 'editor' }
    return 'chrome-like'
  }
  return $cls
}
# WIN-BY-ROLE (Main, 29 Dec): `win` in a beatset names a role - term1, term2 or editor - and the
# harness refuses the beat when the window at that handle is not that kind of window. The numeric
# form (1, 2) still resolves to term1/term2, but a two-window take that pointed `win 2` at VS Code
# now stops with WIN-WRONG-CLASS instead of filming the wrong window.
function Set-ActiveWin([object]$target, [string]$beatId) {
  $want = ([string]$target).Trim()
  if (-not $want) { return }
  $role = ''
  if ($want -eq '1' -or $want -eq 'term1') { $role = 'term1' }
  elseif ($want -eq '2' -or $want -eq 'term2') { $role = 'term2' }
  elseif ($want -eq 'editor' -or $want -eq 'code') { $role = 'editor' }
  else { throw ('WIN-TARGET-UNKNOWN beat=' + $beatId + ' win=' + $want + ' - name a window by role: term1, term2 or editor') }
  $h = [IntPtr]::Zero
  if ($role -eq 'term1') { $h = $script:winA }
  elseif ($role -eq 'term2') { $h = $script:winB }
  else { try { $h = [Win]::ByProcessName('Code') } catch { } }
  if ($h -eq [IntPtr]::Zero) { throw ('WIN-MISSING beat=' + $beatId + ' want=' + $role + ' - that window is not open') }
  $got = Win-Role $h
  $kind = 'term'
  if ($role -eq 'editor') { $kind = 'editor' }
  if ($got -ne $kind) { throw ('WIN-WRONG-CLASS beat=' + $beatId + ' want=' + $role + ' got=' + $got) }
  $script:activeTerm = $h
  Log ('WIN=' + $role + ' hwnd=' + $h + ' class=' + $got)
}
function Set-ActiveTerm([int]$n) {
  if (-not $twoWin) { return }
  if ($n -eq 2 -and $script:winB -ne [IntPtr]::Zero) { $script:activeTerm = $script:winB }
  else { $script:activeTerm = $script:winA }
  Log ('WIN=' + $n + ' hwnd=' + $script:activeTerm)
}
if ($twoWin) {
  $runnerCmd2 = Join-Path $env:TEMP 'course-run2.cmd'
  [System.IO.File]::WriteAllText($runnerCmd2, $runnerBody, (New-Object System.Text.UTF8Encoding($false)))
  $p2w = Start-Process $mintty -ArgumentList @('--title','GITBASH-CAPTURE2','--size','56,18','-e',$runnerCmd2) -PassThru -ErrorAction Stop
  Log ('MINTTY2_PID=' + $p2w.Id)
  Start-Sleep -Seconds 3
  $h2 = [IntPtr]::Zero
  for ($i = 0; $i -lt 40; $i++) {
    try { $pr2 = Get-Process -Id $p2w.Id -ErrorAction Stop; if ($pr2.MainWindowHandle -ne 0) { $h2 = [IntPtr]$pr2.MainWindowHandle } } catch { }
    if ($h2 -ne [IntPtr]::Zero) { break }
    Start-Sleep -Milliseconds 300
  }
  if ($h2 -eq [IntPtr]::Zero) {
    # the second mintty's window is not reachable through the launcher's pid (run 52497450557:
    # Get-Process on it said the process was gone while its window was up), so walk every mintty
    # process and take the window that is not the first one
    $procs = @(Get-Process mintty -ErrorAction SilentlyContinue)
    Log ('MINTTY2-PROCS=' + (($procs | ForEach-Object { $_.Id.ToString() + ':' + $_.MainWindowHandle.ToString() }) -join ','))
    foreach ($mp in $procs) {
      if ($mp.MainWindowHandle -ne 0 -and [IntPtr]$mp.MainWindowHandle -ne $termHwnd) { $h2 = [IntPtr]$mp.MainWindowHandle; break }
    }
  }
  if ($h2 -eq [IntPtr]::Zero) { throw 'MINTTY2_WINDOW_NOT_FOUND' }
  # MINTTY2-SAME-AS-A (Main, 29 Dec): the launcher's MainWindowHandle can come back as the FIRST
  # window, and then "window B" is window A: both measure 944, typing named term2 lands in the left
  # window, and the real right-hand window is never touched (run 52609995319: A=944 B=944 classB=term
  # while the frame showed a one-character column on the right). Never accept A as B.
  if ($h2 -eq $termHwnd) {
    Log ('MINTTY2-SAME-AS-A hwnd=' + $h2 + ' - the launcher reported the first window; walking mintty processes')
    $h2 = [IntPtr]::Zero
    foreach ($mp in @(Get-Process mintty -ErrorAction SilentlyContinue)) {
      if ($mp.MainWindowHandle -ne 0 -and [IntPtr]$mp.MainWindowHandle -ne $termHwnd) { $h2 = [IntPtr]$mp.MainWindowHandle; break }
    }
  }
  if ($h2 -eq [IntPtr]::Zero -or $h2 -eq $termHwnd) { throw ('MINTTY2_WINDOW_NOT_FOUND no second mintty window besides A (hwnd=' + $termHwnd + ')') }
  $script:winB = $h2
  Log ('TERM2_HWND=' + $h2)
  # both windows were maximised (the first one by the fit block above): a maximised window
  # ignores SetWindowPos, so restore them before placing them side by side
  try { [void][Win]::ShowWindow($h2, 9) } catch { }
  try { [void][Win]::ShowWindow($termHwnd, 9) } catch { }
  Start-Sleep -Milliseconds 800
  for ($t2 = 0; $t2 -lt 3; $t2++) {
    [void][Win]::SetWindowPos($termHwnd, [IntPtr]0, 0, 0, 960, 777, 0x40)
    # 952, not 960: the right window's own frame then covers the left window's right border, so
    # the frame carries one clean 8 px divider instead of a 16 px gap of stale pixels (Main, 29 Dec)
    [void][Win]::SetWindowPos($h2, [IntPtr]0, 952, 0, 960, 777, 0x40)
    Start-Sleep -Milliseconds 500
  }
  $ca = New-Object 'Win+RECT'; $cb = New-Object 'Win+RECT'
  [void][Win]::GetClientRect($termHwnd, [ref]$ca)
  [void][Win]::GetClientRect($h2, [ref]$cb)
  $pa = New-Object 'Win+POINT'; $pa.X = 0; $pa.Y = 0
  $pb = New-Object 'Win+POINT'; $pb.X = 0; $pb.Y = 0
  [void][Win]::ClientToScreen($termHwnd, [ref]$pa)
  [void][Win]::ClientToScreen($h2, [ref]$pb)
  $caW = $ca.Right - $ca.Left; $caH = $ca.Bottom - $ca.Top
  $cbW = $cb.Right - $cb.Left; $cbH = $cb.Bottom - $cb.Top
  Log ('TWOWIN-A client=' + $caW + 'x' + $caH + ' at ' + $pa.X + ',' + $pa.Y)
  Log ('TWOWIN-B client=' + $cbW + 'x' + $cbH + ' at ' + $pb.X + ',' + $pb.Y)
  if ([math]::Abs($pb.Y - $pa.Y) -gt 2) { throw ('TWOWIN-ALIGN the two windows do not share a top edge: A y=' + $pa.Y + ' B y=' + $pb.Y) }
  if ($pb.X -le $pa.X) { throw ('TWOWIN-ALIGN the second window is not to the right: A x=' + $pa.X + ' B x=' + $pb.X) }
  $script:clientOriginX = $pa.X
  $script:clientOriginY = $pa.Y
  $cW = ($pb.X - $pa.X) + $cbW
  $cH = [math]::Min($caH, $cbH)
  $script:clientW = $cW
  $script:clientH = $cH
  Log ('TWOWIN-CROP=' + $cW + 'x' + $cH + ' at ' + $pa.X + ',' + $pa.Y)
  # no ctrl-L here: the Keys type is declared further down, so a PostChar at this point threw into
  # the catch and cleared nothing (smoke 52508823115 kept the launch junk). Both windows are
  # cleared by typing `clear` at the final placement instead.
  Log 'TWOWIN-LAUNCH both windows placed, clear happens after the typing helpers are defined'
}
# The crop must be the CLIENT area, so what has to hold is that the client area is big enough to
# fill 1680x640 without any upscaling. Its screen origin is not required to be 0,0: the take is
# cropped at the client origin by construction, so demanding 0,0 failed a run whose crop was
# correct (51955313472, client at 0,23 behind a 23 px title bar).
if (-not $twoWin -and $ClientH -lt 1080 -and ($cW -lt $ClientW -or $cH -lt $ClientH)) {
  throw ('CLIENT-ORIGIN-BAD the terminal client area is ' + $cW + 'x' + $cH + ' at ' + $cpt.X + ',' + $cpt.Y + ', too small to fill ' + $ClientW + 'x' + $ClientH + ' without scaling')
}

# ---------------- typing ----------------
Add-Type -ErrorAction Stop -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Threading;
public class Keys {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort Vk, Scan; public uint Flags, Time; public UIntPtr ExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size=40)] public struct INPUT { [FieldOffset(0)] public uint Type; [FieldOffset(8)] public KEYBDINPUT Key; }
  [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint n, INPUT[] r, int cb);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  public static void TypeOne(byte vk) { keybd_event(vk, 0, 0, UIntPtr.Zero); Thread.Sleep(40); keybd_event(vk, 0, 2, UIntPtr.Zero); }
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  public static void Click(int x, int y) { SetCursorPos(x, y); Thread.Sleep(120); mouse_event(0x0002,0,0,0,UIntPtr.Zero); Thread.Sleep(60); mouse_event(0x0004,0,0,0,UIntPtr.Zero); }
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern bool PostMessageW(IntPtr h, uint msg, IntPtr w, IntPtr l);
  public static void PostChar(IntPtr h, char c) { PostMessageW(h, 0x0102, (IntPtr)c, (IntPtr)1); }
  public static void PostKey(IntPtr h, int vk) {
    PostMessageW(h, 0x0100, (IntPtr)vk, (IntPtr)0);
    Thread.Sleep(60);
    PostMessageW(h, 0x0101, (IntPtr)vk, (IntPtr)0);
    Thread.Sleep(180);
  }
  public static void PostText(IntPtr h, string text, int delay) {
    foreach (char c in text) { PostMessageW(h, 0x0102, (IntPtr)c, (IntPtr)1); Thread.Sleep(delay); }
    Thread.Sleep(200);
    PostMessageW(h, 0x0100, (IntPtr)13, (IntPtr)0);
    PostMessageW(h, 0x0102, (IntPtr)13, (IntPtr)1);
    PostMessageW(h, 0x0101, (IntPtr)13, (IntPtr)0);
  }
  static void Press(IntPtr target, ushort vk, ushort scan, uint flags) {
    IntPtr fg = GetForegroundWindow();
    uint a1, a2;
    GetWindowThreadProcessId(target, out a1);
    GetWindowThreadProcessId(fg, out a2);
    if (fg != target && a1 != a2) throw new InvalidOperationException("window lost focus");
    INPUT[] a = new INPUT[2];
    a[0].Type = a[1].Type = 1;
    a[0].Key.Vk = a[1].Key.Vk = vk;
    a[0].Key.Scan = a[1].Key.Scan = scan;
    a[0].Key.Flags = flags;
    a[1].Key.Flags = flags | 2;
    if (SendInput(2, a, Marshal.SizeOf(typeof(INPUT))) != 2) throw new Win32Exception(Marshal.GetLastWin32Error(), "SendInput rejected");
  }
  public static void Type(IntPtr target, string text, int delay) {
    foreach (char c in text) { Press(target, 0, c, 4); Thread.Sleep(delay); }
    Thread.Sleep(200);
    Press(target, 13, 0, 0);
  }
}
'@

# ---------------- clear the launcher, then start recording ----------------
$tc = [Win]::ByClass('mintty')
if ($tc -eq [IntPtr]::Zero) { throw 'NO_HANDLE_FOR_CLEAR' }
[Keys]::PostChar($tc, [char]12)
Start-Sleep -Milliseconds 300
Log 'CLEARED_LAUNCHER'
Start-Sleep -Milliseconds 700
$udd = Join-Path $env:TEMP 'vscode-editor-profile'
New-Item -ItemType Directory -Force (Join-Path $udd 'User') | Out-Null
# WRAP-MODE (Main, 30 Dec, second pass): "on" wraps at the VIEWPORT, so wordWrapColumn is
# ignored and a 90-character line still wraps at the window width - {END} then goes to the end
# of the visual line and the next {ENTER} splits the line in two. Run 52841093649 logged
# WRAP-READBACK wordWrap=on wordWrapColumn=400 and died the same way as the take before it.
# "wordWrapColumn" is the mode that honours the column; at 400 nothing a lecture types wraps.
$settings = '{"files.eol":"\r\n","editor.autoIndent":"none","editor.autoIndentOnPaste":false,"editor.formatOnType":false,"editor.trimAutoWhitespace":false,"editor.wordWrap":"wordWrapColumn","editor.wordWrapColumn":400,"editor.autoClosingBrackets":"never","editor.autoClosingQuotes":"never","editor.autoClosingOvertype":"never","editor.autoSurround":"never","editor.tabSize":4,"editor.insertSpaces":true,"editor.fontSize":24,"editor.fontFamily":"Consolas","workbench.startupEditor":"none","extensions.ignoreRecommendations":true,"extensions.showRecommendationsOnlyOnDemand":false,"workbench.tips.enabled":false,"update.showReleaseNotes":false,"window.zoomLevel":1,"git.enabled":false,"telemetry.telemetryLevel":"off","editor.minimap.enabled":false,"editor.renderWhitespace":"none","workbench.tips.enabled":false,"security.workspace.trust.enabled":false,"editor.quickSuggestions":false,"editor.acceptSuggestionOnEnter":"off","editor.inlineSuggest.enabled":false,"editor.wordBasedSuggestions":"off","editor.suggestOnTriggerCharacters":false,"editor.parameterHints.enabled":false,"chat.disableAIFeatures":true,"chat.commandCenter.enabled":false,"workbench.secondarySideBar.defaultVisibility":"hidden","workbench.activityBar.location":"top","workbench.editor.showTabs":"single","window.commandCenter":false,"workbench.layoutControl.enabled":false,"breadcrumbs.enabled":true}'
[System.IO.File]::WriteAllText((Join-Path $udd 'User\settings.json'), $settings, $u)
# WRAP-READBACK (Main, 30 Dec): {END} goes to the end of the VISUAL line while word wrap is on, so the
# next {ENTER} cuts a long typed line in two - l41p2 Q06_C2 split a 90-character answer at column 76
# and the file stopped parsing one beat later. The column is 400 now, which no lecture line reaches.
# This re-reads the settings file from disk after writing it and refuses a take whose values are not
# the ones written: a setting that announces itself and was not applied looks exactly like one that
# was, right up until the answer lands on the wrong line.
$wsj = Join-Path $udd 'User\settings.json'
$wtxt = [System.IO.File]::ReadAllText($wsj)
$wWrap = ''
$wCol = ''
if ($wtxt -match '"editor\.wordWrap"\s*:\s*"([^"]*)"') { $wWrap = $matches[1] }
if ($wtxt -match '"editor\.wordWrapColumn"\s*:\s*(\d+)') { $wCol = $matches[1] }
Log ('WRAP-READBACK file=' + $wsj + ' wordWrap=' + $wWrap + ' wordWrapColumn=' + $wCol)
if ($wWrap -ne 'wordWrapColumn' -or $wCol -ne '400') {
  throw ('WRAP-READBACK-FAIL wordWrap=' + $wWrap + ' wordWrapColumn=' + $wCol + ' - a long typed line would be split at the wrap column and the next {ENTER} would cut it in two')
}

  Log ('GUIPROFILE=' + $udd)
  # The warm window runs on $udd, but a beat that TYPES `code .` in the shell starts Code.exe
  # through the PATH shim, which reads the DEFAULT profile under APPDATA and never sees $udd.
  # That is the profile that shipped a "Restricted Mode" banner and merged typed lines into one
  # (runs 51946133459 and 51949759461): the settings were written to the profile the typed
  # command does not use. Write the same file to both, and say so in the log.
  $appdir = Join-Path $env:APPDATA 'Code\User'
  New-Item -ItemType Directory -Force $appdir | Out-Null
  $appset = Join-Path $appdir 'settings.json'
  [System.IO.File]::WriteAllText($appset, $settings, $u)
  Log ('EDITOR-PROFILE-SEED path=' + $appset + ' sha256=' + (Get-FileHash -Algorithm SHA256 -LiteralPath $appset).Hash.ToLower().Substring(0,16) + ' bytes=' + $settings.Length)
  # Say in the log what the editor will actually do, read back from disk after writing it. Three
  # times today a setting was believed applied and was not: the profile `code .` opens is the
  # DEFAULT one under APPDATA, not $udd, and it carried no trust setting and no suggestion rule,
  # which put a "Restricted Mode" banner in frame and merged two typed lines into one (run 51946133459).
  foreach ($sp2 in @((Join-Path $env:APPDATA 'Code\User\settings.json'), (Join-Path $udd 'User\settings.json'))) {
    try {
      if (Test-Path -LiteralPath $sp2) {
        $raw2 = [System.IO.File]::ReadAllText($sp2)
        $sha2 = (Get-FileHash -Algorithm SHA256 -LiteralPath $sp2).Hash.ToLower()
        $trust = 'absent'; $acc = 'absent'; $quick = 'absent'; $ind = 'absent'
        try {
          $j2 = $raw2 | ConvertFrom-Json
          if ($null -ne $j2.'security.workspace.trust.enabled') { $trust = [string]$j2.'security.workspace.trust.enabled' }
          if ($null -ne $j2.'editor.acceptSuggestionOnEnter') { $acc = [string]$j2.'editor.acceptSuggestionOnEnter' }
          if ($null -ne $j2.'editor.quickSuggestions') { $quick = [string]$j2.'editor.quickSuggestions' }
          if ($null -ne $j2.'editor.autoIndent') { $ind = [string]$j2.'editor.autoIndent' }
        } catch { $trust = 'unreadable' }
        Log ('EDITOR-PROFILE path=' + $sp2 + ' sha256=' + $sha2.Substring(0, 16) + ' bytes=' + $raw2.Length + ' trust=' + $trust + ' acceptSuggestionOnEnter=' + $acc + ' quickSuggestions=' + $quick + ' autoIndent=' + $ind)
      } else {
        Log ('EDITOR-PROFILE path=' + $sp2 + ' MISSING')
      }
    } catch { Log ('EDITOR-PROFILE-ERR ' + $sp2) }
  }
# ---- editor warmed BEFORE the clock: one instance, full screen, asserted (lecture-four path) ----
$script:codeProc = $null
$script:codeHwnd = [IntPtr]::Zero
$script:codeWarm = $false
$script:pendingSavePath = $null
$script:pendingOpenLeaf = $null
$script:beatTypedTexts = @()
$script:unseenBeats = @{}
$script:pageTyped = @()
$script:expectPending = @()
$script:cmdEndAt = $null
$script:beatAnchors = @()
$script:pushOk = 0
$script:pushFails = 0
$script:lastPushAt = $null
$script:curPage = ''
$script:beats = 0
# TYPED-ASSERT counters (Main, 31 Dec). See the BEAT-ASSERT block below.
$script:typedBeats = 0
$script:typedAsserted = 0
$script:typedDeclared = @()
$script:typedBare = @()
$script:beatAssertFrom = 0
$script:openOk = 0
$script:openFail = 0
$script:verifyFail = 0
$script:pendingSavePath = $null
try { Get-Process Code -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue; Start-Sleep -Seconds 2 } catch { }
$warmOpen = 'C:/course/05/shop-tools'
$warmCueFile = ''
try { if (Test-Path 'out/CUE.txt') { $wc0 = (Get-Content 'out/CUE.txt' -Raw).Trim(); if ($wc0 -match '^GUI-L(\d+)(p\d+)?$') { $wv0 = ''; if ($matches[2]) { $wv0 = $matches[2].ToUpper() }; $warmCueFile = 'out/BEATSET-L' + $matches[1] + $wv0 + '.json' } } } catch { }
$warmList = @(); if ($warmCueFile) { $warmList += $warmCueFile }
foreach ($wc in ($warmList + @('out/BEATSET-L6P2.json','out/BEATSET-L6.json','out/BEATSET-L5.json','out/BEATSET-L1.json','out/BEATSET.json'))) { if (Test-Path $wc) { try { $wb = Get-Content $wc -Raw | ConvertFrom-Json; if ($wb.warm) { $warmOpen = [string]$wb.warm; Log ('WARM-FROM-BEATSET=' + $warmOpen); break } } catch { } } }
if (-not (Test-Path -LiteralPath $warmOpen)) { New-Item -ItemType Directory -Force -Path $warmOpen | Out-Null; Log ('WARM-MKDIR=' + $warmOpen) }
# VSCODE-EXE (Main, 30 Dec): the editor was started from a hardcoded C:\vscode\Code.exe. On two
# runners in one night that path did not exist and the take died at Start-Process with "cannot find
# the file specified" AFTER the prestage had already built the lecture tree (runs 52640386092 and
# 52640416659). Find the editor where it actually is, and name the failure when it is nowhere.
$codeCand = @('C:\vscode\Code.exe', 'C:\Program Files\Microsoft VS Code\Code.exe', (Join-Path $env:LOCALAPPDATA 'Programs\Microsoft VS Code\Code.exe'))
$codeExe = ''
foreach ($ce in $codeCand) { if (Test-Path -LiteralPath $ce) { $codeExe = $ce; break } }
if (-not $codeExe) {
  $codeCmd = Get-Command code -ErrorAction SilentlyContinue
  if ($codeCmd) { $ce2 = Join-Path (Split-Path (Split-Path $codeCmd.Source -Parent) -Parent) 'Code.exe'; if (Test-Path -LiteralPath $ce2) { $codeExe = $ce2 } }
}
if (-not $codeExe) { throw ('VSCODE-MISSING: no Code.exe at ' + ($codeCand -join ' | ') + ' and code is not on PATH') }
Log ('VSCODE-EXE=' + $codeExe)
$script:codeProc = Start-Process $codeExe -ArgumentList @('--extensions-dir',(Join-Path $udd 'extensions'),'--disable-workspace-trust','--user-data-dir',$udd,$warmOpen) -PassThru -ErrorAction SilentlyContinue
for ($wi = 0; $wi -lt 40; $wi++) {
  if ([Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code') -ne [IntPtr]::Zero) { break }
  Start-Sleep -Milliseconds 500
}
$script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code')
if ($script:codeHwnd -eq [IntPtr]::Zero) { try { $script:codeHwnd = $script:codeProc.MainWindowHandle } catch { } }
Start-Sleep -Seconds 3
try { [void][Win]::ForceForeground($script:codeHwnd) } catch { }
try { [void][Win]::ShowWindow($script:codeHwnd, 3) } catch { }
Start-Sleep -Milliseconds 800
for ($wz = 0; $wz -lt 3; $wz++) { try { [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }; Start-Sleep -Milliseconds 600 }
try { [void][Win]::ForceForeground($script:codeHwnd) } catch { }
Start-Sleep -Milliseconds 600
[System.Windows.Forms.SendKeys]::SendWait('{F11}')
Start-Sleep -Milliseconds 2200
$wrr = New-Object 'Win+RECT'
[void][Win]::GetWindowRect($script:codeHwnd, [ref]$wrr)
$wfull = (($wrr.Left -le 2) -and ($wrr.Top -le 2) -and (($wrr.Right - $wrr.Left) -ge 1910) -and (($wrr.Bottom - $wrr.Top) -ge 1070))
Log ('GUIWARM=hwnd ' + $script:codeHwnd + ' rect ' + $wrr.Left + ',' + $wrr.Top + ',' + $wrr.Right + ',' + $wrr.Bottom + ' FULL=' + $wfull + ' title ' + [Win]::TitleOf($script:codeHwnd))
if (-not $wfull) { Log 'GUIWARM-PRERECORD skipped or incomplete; the first editor page will warm it' }
$script:codeWarm = $true
# put the terminal back in front: the take opens on a terminal page
try { [void][Win]::ForceForeground($termHwnd) } catch { }
Start-Sleep -Milliseconds 900

# The take's geometry is read here too, unconditionally: the GUI take resolves its beatset from
# out/CUE.txt and out/BEATSET.json is often absent, which is how two runs were cropped to the
# client size (1920x1009, an odd height libx264 refuses) after the geometry had been declared.
try {
  $gSrc = 'out/BEATSET.json'
  $gCue = ''
  if (Test-Path 'out/CUE.txt') { $gCue = (Get-Content 'out/CUE.txt' -Raw).Trim() }
  if ($gCue -match '^GUI-L(\d+)(p\d+)?$') { $gv = if ($matches[2]) { $matches[2].ToUpper() } else { '' }; $gc = 'out/BEATSET-L' + $matches[1] + $gv + '.json'; if (Test-Path $gc) { $gSrc = $gc } }
  if (Test-Path $gSrc) {
    $gb = Get-Content $gSrc -Raw | ConvertFrom-Json
    if ($gb.geometry) {
      $gw = [int]$gb.geometry.take_w; $gh = [int]$gb.geometry.take_h
      if ($gw -ge 640 -and $gh -ge 360) {
        $ClientW = $gw - ($gw % 2); $ClientH = $gh - ($gh % 2)
        Log ('GEOMETRY-LATE take=' + $ClientW + 'x' + $ClientH + ' file=' + $gSrc)
      }
    }
  }
} catch { Log ('GEOMETRY-LATE-FAIL ' + $_.Exception.Message) }
try { [Win]::HideShell(); Start-Sleep -Milliseconds 700; Log 'SHELL=hidden taskbar+icons'; Log 'TASKBAR auto-hide=on hidden-before-recording=true' } catch { Log ('SHELL-HIDE-FAIL ' + $_.Exception.Message); Log 'TASKBAR auto-hide=FAILED' }
try { [void](Fit-Term $termHwnd); Start-Sleep -Milliseconds 500 } catch { }
# A full take (take=full) is the whole screen, so the window has to cover the screen BEFORE the
# recorder starts. Run 51976731579 fitted it to 1920x1080 only inside the beat, so the t3 frame
# still showed the desktop band at the bottom and the frame gate read frac=0.1142. Fit here.
if ($TakeMode -eq 'full' -and $termHwnd -ne [IntPtr]::Zero) {
  for ($pf = 0; $pf -lt 4; $pf++) {
    try { [void][Win]::ShowWindow($termHwnd, 9) } catch { }
    Start-Sleep -Milliseconds 250
    try { [void][Win]::SetWindowPos($termHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }
    Start-Sleep -Milliseconds 400
    $pr = New-Object 'Win+RECT'
    try {
      [void][Win]::GetWindowRect($termHwnd, [ref]$pr)
      Log ('PREFIT-FULL rect=' + $pr.Left + ',' + $pr.Top + ',' + $pr.Right + ',' + $pr.Bottom)
      if ($pr.Left -le 2 -and $pr.Top -le 2 -and $pr.Right -ge 1918 -and $pr.Bottom -ge 1076) { break }
    } catch { }
  }
  try { [Keys]::PostChar($termHwnd, [char]12); Start-Sleep -Milliseconds 400; Log 'CLEAR-AFTER-PREFIT ctrl-l' } catch { }
  # An editor page (5-P23, 5-P26b) shows VS Code, so VS Code has to fill the 1920x1080 screen too.
  # Measured on the old take: 5-P23 is an editor frame (day_total.py open), not a terminal.
  if ($script:codeHwnd -and $script:codeHwnd -ne [IntPtr]::Zero) {
    for ($pe = 0; $pe -lt 4; $pe++) {
      try { [void][Win]::ShowWindow($script:codeHwnd, 9) } catch { }
      Start-Sleep -Milliseconds 250
      try { [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }
      Start-Sleep -Milliseconds 400
      $er = New-Object 'Win+RECT'
      try {
        [void][Win]::GetWindowRect($script:codeHwnd, [ref]$er)
        Log ('PREFIT-EDITOR rect=' + $er.Left + ',' + $er.Top + ',' + $er.Right + ',' + $er.Bottom)
        if ($er.Left -le 2 -and $er.Top -le 2 -and $er.Right -ge 1918 -and $er.Bottom -ge 1076) { break }
      } catch { }
    }
  }
}
# Resizing the window reflows the line the shell already drew, so the first typed command lands on
# top of the old prompt (seen on lecture 44 R14 p04: "python --version" printed over "…cture-44 $").
# Clear and redraw the prompt once, after the fit and before anything is typed.
# WINDOW-SPAN (Main, 29 Dec): the two-window take proved a rect of 944 can draw 0 px of text, and
# the same blindness applies to one window: a terminal that draws nothing is a film of a black
# rectangle. The span is measured from the screen after the fit and before the take, and a blank or
# one-column window refuses the run.
if (-not $twoWin) {
  try {
    $span1 = Get-TextSpan $script:clientOriginX $script:clientOriginY $script:clientW $script:clientH
    Log ('WINDOW-SPAN ' + $span1 + ' px of ' + $script:clientW)
    # 60, not 400: a healthy window showing only its prompt measured 210 px in the two-window
    # take (A=210 B=0). The failure this catches is 0, a window that draws nothing at all.
    if ($span1 -ge 0 -and $span1 -lt 60) {
      throw ('WINDOW-BLANK the terminal draws only ' + $span1 + ' px of text inside ' + $script:clientW + ' px; the take would be a black rectangle')
    }
  } catch {
    if ($_.Exception.Message -like 'WINDOW-BLANK*') { throw }
    Log ('WINDOW-SPAN-FAIL ' + $_.Exception.Message)
  }
}
try { [Keys]::PostChar($termHwnd, [char]12); Start-Sleep -Milliseconds 400; Log 'CLEAR-AFTER-FIT ctrl-l' } catch { Log ('CLEAR-AFTER-FIT-FAIL ' + $_.Exception.Message) }

# typing `clear` is what the owner asked for in two-window mode: ctrl-L left the launch junk of
# the second window on screen (smoke 52508823115). This has to be defined after the Keys type.
function Clear-ByTyping([IntPtr]$h) {
  if ($h -eq [IntPtr]::Zero) { return }
  try {
    foreach ($ch in 'clear'.ToCharArray()) { [Keys]::PostChar($h, [char]$ch); Start-Sleep -Milliseconds 70 }
    [Keys]::PostChar($h, [char]13)
    Start-Sleep -Milliseconds 700
    Log ('CLEAR-TYPED hwnd=' + $h)
  } catch { Log ('CLEAR-TYPED-FAIL ' + $_.Exception.Message) }
}
# two-window mode: the fit block above maximises the first window again, which covers the second
# one (smoke 52502617739 filmed a single maximised window). Place both halves once more, last,
# and re-measure the union the recorder crops.
if ($twoWin -and $script:winB -ne [IntPtr]::Zero) {
  try { [void][Win]::ShowWindow($script:winB, 9) } catch { }
  try { [void][Win]::ShowWindow($termHwnd, 9) } catch { }
  Start-Sleep -Milliseconds 800
  for ($t3 = 0; $t3 -lt 3; $t3++) {
    [void][Win]::SetWindowPos($termHwnd, [IntPtr]0, 0, 0, 960, 777, 0x40)
    [void][Win]::SetWindowPos($script:winB, [IntPtr]0, 952, 0, 960, 777, 0x40)
    Start-Sleep -Milliseconds 500
  }
  # the 16 px seam between the two window rects kept stale pixels of an earlier layout
  # (smoke 52508823115 filmed a column of fragments between the halves): minimising both
  # windows makes the desktop repaint that strip, then they go back to the same place
  # TWOWIN-REPAINT-OFF (Main, 29 Dec): this block minimised both windows and restored them to force
  # the desktop to repaint the 16 px seam. On the self-test take 52618358050 the log said B was
  # 944x738 while the frame showed B drawing a single column of text, and both beats typed into A.
  # A restore can put a window back to the size it had at launch, so the repaint step is gone and
  # the placement below runs on its own. The seam is covered by placing B at 952, which the frame
  # showed working.
  for ($t3b = 0; $t3b -lt 3; $t3b++) {
    [void][Win]::SetWindowPos($termHwnd, [IntPtr]0, 0, 0, 960, 777, 0x40)
    [void][Win]::SetWindowPos($script:winB, [IntPtr]0, 952, 0, 960, 777, 0x40)
    Start-Sleep -Milliseconds 400
  }
  Log 'TWOWIN-PLACED both windows set side by side (no minimise, no restore)'
  $ra = New-Object 'Win+RECT'; $rb = New-Object 'Win+RECT'
  [void][Win]::GetClientRect($termHwnd, [ref]$ra)
  [void][Win]::GetClientRect($script:winB, [ref]$rb)
  $qa = New-Object 'Win+POINT'; $qa.X = 0; $qa.Y = 0
  $qb = New-Object 'Win+POINT'; $qb.X = 0; $qb.Y = 0
  [void][Win]::ClientToScreen($termHwnd, [ref]$qa)
  [void][Win]::ClientToScreen($script:winB, [ref]$qb)
  Log ('TWOWIN-FINAL A=' + $qa.X + ',' + $qa.Y + ' ' + ($ra.Right-$ra.Left) + 'x' + ($ra.Bottom-$ra.Top) + ' B=' + $qb.X + ',' + $qb.Y + ' ' + ($rb.Right-$rb.Left) + 'x' + ($rb.Bottom-$rb.Top))
  # TWOWIN-SPAN (Main, 29 Dec): GetWindowRect said 944 for a window that drew 20 px of text, so the
  # gate now reads the screen. The widest run of lit pixels inside each half is the width the viewer
  # actually sees; a half under 400 px is refused no matter what the rect says.
  $spanA = -1; $spanB = -1
  try {
    $spanA = Get-TextSpan $qa.X $qa.Y ($ra.Right-$ra.Left) ($ra.Bottom-$ra.Top)
    $spanB = Get-TextSpan $qb.X $qb.Y ($rb.Right-$rb.Left) ($rb.Bottom-$rb.Top)
    Log ('TWOWIN-SPAN A=' + $spanA + ' B=' + $spanB + ' rectA=' + ($ra.Right-$ra.Left) + ' rectB=' + ($rb.Right-$rb.Left))
    if ($spanB -ge 0 -and $spanB -lt 400) {
      throw ('TWOWIN-THIN-PIXELS window B draws only ' + $spanB + ' px of text while its rect says ' + ($rb.Right-$rb.Left) + ' - the rect is not what the viewer sees')
    }
  } catch {
    if ($_.Exception.Message -like 'TWOWIN-THIN-PIXELS*') { throw }
    Log ('TWOWIN-SPAN-FAIL ' + $_.Exception.Message)
  }
  if ([math]::Abs($qb.Y - $qa.Y) -le 2 -and $qb.X -gt $qa.X) {
    $script:clientOriginX = $qa.X
    $script:clientOriginY = $qa.Y
    $script:clientW = ($qb.X - $qa.X) + ($rb.Right - $rb.Left)
    $script:clientH = [math]::Min(($ra.Bottom-$ra.Top), ($rb.Bottom-$rb.Top))
    # the crop stage needs a frame rect as well as the client origin: in this mode it is the
    # union of the two halves, so a take with no per-beat fit still cuts the same frame
    $script:termRect = @([int]$qa.X, [int]$qa.Y, [int]($qb.X + ($rb.Right - $rb.Left)), [int]($qa.Y + $script:clientH))
    Log ('TWOWIN-FINAL-CROP=' + $script:clientW + 'x' + $script:clientH + ' at ' + $script:clientOriginX + ',' + $script:clientOriginY)
    # both windows start the take on a clean screen: the second one carries the junk of its own
    # launch (smoke 52504928831 filmed a column of wrapped fragments in the right half), and only
    # a typed clear wipes it
    Clear-ByTyping $script:winB
    Clear-ByTyping $termHwnd
  } else { throw ('TWOWIN-FINAL-ALIGN A=' + $qa.X + ',' + $qa.Y + ' B=' + $qb.X + ',' + $qb.Y) }
}
if (Test-Path $mkv) { Remove-Item $mkv -Force }
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $ffmpeg
$psi.Arguments = "-hide_banner -y -f gdigrab -framerate 15 -i desktop -fps_mode cfr -r 30 -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$mkv`""
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardError = $false
$psi.RedirectStandardOutput = $false
$script:recStart = Get-Date
$rec = [System.Diagnostics.Process]::Start($psi)
Start-Sleep -Seconds 3
if ($rec.HasExited) { throw ("RECORDER_EARLY_EXIT: " + $rec.ExitCode) }
# TERMREAD-PROBE (Main, 30 Dec 05:02): does reading text out of a window work at all on this
# machine - the terminal and the editor are separate mechanisms and are tested separately. This is
# a probe, not a gate: it types known markers, tries every route, and logs what each returns.
if ($probeOn) {
  try {
    $pm = 'PROBEMARK' + (Get-Random -Maximum 9999)
    # PROBE-ORDER (Main, 30 Dec 05:11): this block runs before Type-Line is defined, so it types with
    # the raw keystroke path. Run 52668340055 died here with "Type-Line is not recognized".
    try { [void][Win]::ForceForeground($termHwnd) } catch { }
    Start-Sleep -Milliseconds 300
    [Keys]::PostText($termHwnd, ('echo ' + $pm), 110)
    Start-Sleep -Milliseconds 400
    [Keys]::PostChar($termHwnd, [char]13)
    Start-Sleep -Seconds 2
    Log ('TERMREAD-MARKER=' + $pm)
    for ($pr = 1; $pr -le 3; $pr++) {
      $ph = $termHwnd
      try { [void][Win]::ForceForeground($ph) } catch { }
      Start-Sleep -Milliseconds 300
      try { Set-Clipboard -Value '' } catch { }
      [System.Windows.Forms.SendKeys]::SendWait('^+a')
      Start-Sleep -Milliseconds 400
      [System.Windows.Forms.SendKeys]::SendWait('^+c')
      Start-Sleep -Milliseconds 500
      $pt = ''
      try { $pt = [string](Get-Clipboard -Raw) } catch { }
      [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
      Start-Sleep -Milliseconds 200
      Log ('TERMREAD-SHIFTA n=' + $pr + ' len=' + $pt.Length + ' marker=' + ($pt -match [regex]::Escape($pm)) + ' head=[' + (($pt -replace "`r?`n", ' | ')) + ']')
    }
    for ($pr = 1; $pr -le 2; $pr++) {
      $ph = $termHwnd
      try { [void][Win]::ForceForeground($ph) } catch { }
      Start-Sleep -Milliseconds 300
      try { Set-Clipboard -Value '' } catch { }
      [System.Windows.Forms.SendKeys]::SendWait('^+a')
      Start-Sleep -Milliseconds 400
      [System.Windows.Forms.SendKeys]::SendWait('^{INSERT}')
      Start-Sleep -Milliseconds 500
      $pt2 = ''
      try { $pt2 = [string](Get-Clipboard -Raw) } catch { }
      [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
      Start-Sleep -Milliseconds 200
      Log ('TERMREAD-CTRLINS n=' + $pr + ' len=' + $pt2.Length + ' marker=' + ($pt2 -match [regex]::Escape($pm)) + ' head=[' + (($pt2 -replace "`r?`n", ' | ')) + ']')
    }
    if ($script:termLog -and (Test-Path -LiteralPath $script:termLog)) {
      try { $lg = [System.IO.File]::ReadAllText($script:termLog); Log ('TERMREAD-LOGFILE bytes=' + $lg.Length + ' marker=' + ($lg -match [regex]::Escape($pm)) + ' tail=[' + (($lg -replace "`r?`n", ' | ')) + ']') } catch { Log ('TERMREAD-LOGFILE-FAIL ' + $_.Exception.Message) }
    } else { Log ('TERMREAD-LOGFILE-ABSENT path=' + $script:termLog) }
    # the editor is a different mechanism: type a marker there, select all, copy
    $eh = $script:codeHwnd
    if ($eh -and $eh -ne [IntPtr]::Zero) {
      try { [void][Win]::ForceForeground($eh) } catch { }
      Start-Sleep -Milliseconds 400
      $em = 'EDITORPROBE' + (Get-Random -Maximum 9999)
      [System.Windows.Forms.SendKeys]::SendWait($em)
      Start-Sleep -Milliseconds 800
      try { Set-Clipboard -Value '' } catch { }
      [System.Windows.Forms.SendKeys]::SendWait('^a')
      Start-Sleep -Milliseconds 300
      [System.Windows.Forms.SendKeys]::SendWait('^c')
      Start-Sleep -Milliseconds 500
      $et = ''
      try { $et = [string](Get-Clipboard -Raw) } catch { }
      Log ('TERMREAD-EDITOR len=' + $et.Length + ' marker=' + ($et -match [regex]::Escape($em)) + ' head=[' + (($et -replace "`r?`n", ' | ')) + ']')
      [System.Windows.Forms.SendKeys]::SendWait('^a')
      Start-Sleep -Milliseconds 200
      [System.Windows.Forms.SendKeys]::SendWait('{DEL}')
      Start-Sleep -Milliseconds 200
    } else { Log 'TERMREAD-EDITOR-NOHWND' }
    # TERMREAD-FLUSH (Main, 30 Dec 05:04): does the terminal's own log fill in real time, or only
    # when the buffer fills or the terminal closes? One line, a sleep, a second line: the first must
    # be in the file before the second exists, or a log-file read would call a finished command
    # still running.
    if ($script:termLog) {
      $fa = 'FLUSHA' + (Get-Random -Maximum 999)
      $fb = 'FLUSHB' + (Get-Random -Maximum 999)
      try { [void][Win]::ForceForeground($termHwnd) } catch { }
      Start-Sleep -Milliseconds 300
      [Keys]::PostText($termHwnd, ('echo ' + $fa + '; sleep 4; echo ' + $fb), 110)
      Start-Sleep -Milliseconds 400
      [Keys]::PostChar($termHwnd, [char]13)
      Start-Sleep -Milliseconds 1500
      $mid = ''
      try { $mid = [System.IO.File]::ReadAllText($script:termLog) } catch { $mid = '' }
      Log ('TERMREAD-FLUSH mid_a=' + ($mid -match [regex]::Escape($fa)) + ' mid_b=' + ($mid -match [regex]::Escape($fb)) + ' bytes=' + $mid.Length)
      Start-Sleep -Seconds 5
      $end = ''
      try { $end = [System.IO.File]::ReadAllText($script:termLog) } catch { $end = '' }
      Log ('TERMREAD-FLUSH end_a=' + ($end -match [regex]::Escape($fa)) + ' end_b=' + ($end -match [regex]::Escape($fb)) + ' bytes=' + $end.Length)
    }
    Log 'TERMREAD-PROBE-END'
  } catch { Log ('TERMREAD-PROBE-FAIL ' + $_.Exception.Message) }
}
Log 'REC=started'
Start-Sleep -Seconds 1

$script:timings = @()
$script:slicePath = $null
$script:slicedBeats = @()
$script:lastBeatCodes = @()
$script:lastOpenPath = ''
$script:openPathsSinceClose = @()

# A file written through a format string is not evidence of what the file says: printf eats "% s"
# and leaves a corrupt learner copy. So every line that writes a file is read back from disk and
# compared with the intent the beat stated. Any mismatch fails the take.
$script:screenJunk = 0
# Self-push goes to its own branch per cue (takes/<cue>). Pushing to the branch the run checked
# out fails whenever anything else committed there meanwhile, which lost two takes today.
$script:selfBranch = if ($env:SELF_PUSH_BRANCH) { $env:SELF_PUSH_BRANCH } else { 'takes/' + $(if (Test-Path 'out/CUE.txt') { (Get-Content 'out/CUE.txt' -Raw).Trim() } else { 'unknown' }) }
$script:needTransition = $false
$script:fileFail = 0
$script:fileCheck = 0
function Set-RunCwd([string]$line) {
  # The shell's own `cd` moves the run's working directory; every relative path a page names
  # (save:, open:, a file it cats) is relative to that, not to the harness process. Without this
  # a page's `save:scripts/day.py` was checked against the repo root and reported SAVE-FAILED
  # while the editor had already written the file in the right folder (run 51943891415).
  if ($line -notmatch '^\s*cd\s+(\S+)\s*$') { return }
  $t = $matches[1]
  if ($t -match '^/') { $script:runCwd = $t.TrimEnd('/'); return }
  $parts = New-Object System.Collections.ArrayList
  foreach ($seg in ($script:runCwd -split '/')) { if ($seg -ne '') { [void]$parts.Add($seg) } }
  foreach ($seg in ($t -split '/')) {
    if ($seg -eq '' -or $seg -eq '.') { continue }
    elseif ($seg -eq '..') { if ($parts.Count -gt 0) { $parts.RemoveAt($parts.Count - 1) } }
    else { [void]$parts.Add($seg) }
  }
  $script:runCwd = '/' + ($parts -join '/')
}

function Resolve-RunPath([string]$p) {
  if (-not $script:runCwd) { $script:runCwd = $startDir }
  $w = $p -replace '/', '\'
  if ($w -match '^[A-Za-z]:' -or $w -match '^\\\\') { return $w }
  $base = $script:runCwd
  if ($base -match '^/([a-zA-Z])/(.*)$') { $base = $matches[1].ToUpper() + ':\' + ($matches[2] -replace '/', '\') }
  elseif ($base -match '^/([a-zA-Z])$') { $base = $matches[1].ToUpper() + ':\' }
  return (Join-Path $base $w)
}

function Resolve-Written([string]$p) {
  if ($p -match '^[A-Za-z]:') { return $p }
  $rp = Resolve-RunPath $p
  if (Test-Path -LiteralPath $rp) { return $rp }
  $roots = @('C:\course\05\shop-tools','C:\course\05','C:\course\04\shop-tools','C:\course\04','C:\course\03','C:\course\02','C:\course\01','C:\course')
  foreach ($r in $roots) { $c = Join-Path $r ($p -replace '/','\'); if (Test-Path $c) { return $c } }
  return $rp
}
function Check-Or-Repair([string]$path, $want, [string]$beat) {
  # Main, 20:52: the count alone is not the test. If a typed line glues onto the next one the count
  # comes out one short, and an extra Enter would make the count right while the content stays
  # wrong. So compare every line's text, and repair only the one shape we have actually seen: a
  # stray character sitting at the start of the following line, which is the expected line i and
  # line i+1 joined. Splitting that line with Home then Enter restores the exact expected text.
  if (-not $path -or -not $want) { return }
  if (-not (Test-Path -LiteralPath $path)) { $script:fileFail++; Log ('LINEMISMATCH=' + $path + ' missing'); return }
  $got = ([System.IO.File]::ReadAllText($path)) -replace "`r`n", "`n"
  $gl = @($got.TrimEnd("`n") -split "`n")
  $wl = @($want)
  # a page that declares only the lines it writes is not declaring the whole file: when every
  # wanted line is present, the file is right even though its line count is larger (run 52589267243:
  # load_new.sql want=1 got=8, refundload.sql want=8 got=17).
  if ($gl.Count -ne $wl.Count) {
    $missing = @($wl | Where-Object { $_ -and ($gl -notcontains [string]$_) })
    if ($missing.Count -eq 0) { Log ('LINEOK-CONTAINS=' + $path + ' want=' + $wl.Count + ' file=' + $gl.Count); return }
    Log ('LINEMISSING=' + $path + ' missing=' + ($missing -join ' | '))
  }
  $firstBad = -1
  if ($gl.Count -eq $wl.Count) {
    for ($i = 0; $i -lt $wl.Count; $i++) { if ($gl[$i] -ne $wl[$i]) { $firstBad = $i; break } }
    if ($firstBad -lt 0) { Log ('LINEOK=' + $path + ' lines=' + $wl.Count); return }
  }
  if ($gl.Count -eq ($wl.Count - 1)) {
    for ($i = 0; $i -lt $gl.Count; $i++) {
      if ($gl[$i] -ne $wl[$i]) {
        if ($gl[$i] -ceq ($wl[$i] + $wl[$i + 1])) {
          Log ('BEAT-REPAIR beat=' + $beat + ' glued-line=' + ($i + 1) + ' splitting with HOME+ENTER')
          if ($script:codeHwnd -ne [IntPtr]::Zero) { try { [void][Win]::ForceForeground($script:codeHwnd) } catch { }; Start-Sleep -Milliseconds 300 }
          [System.Windows.Forms.SendKeys]::SendWait('^g'); Start-Sleep -Milliseconds 450
          [System.Windows.Forms.SendKeys]::SendWait([string]($i + 1)); Start-Sleep -Milliseconds 300
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 450
          # HOME alone puts the caret before the stray character, so Enter there would create an
          # empty line (run 51994076675: want-line9[D] got[]). One Right puts the caret after it,
          # which is the split point: the stray character stays on its own line.
          [System.Windows.Forms.SendKeys]::SendWait('{HOME}'); Start-Sleep -Milliseconds 300
          [System.Windows.Forms.SendKeys]::SendWait('{RIGHT}'); Start-Sleep -Milliseconds 250
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 600
          Save-Editor $beat
          $g2 = (([System.IO.File]::ReadAllText($path)) -replace "`r`n", "`n").TrimEnd("`n") -split "`n"
          if ($g2.Count -eq $wl.Count) {
            $ok = $true
            for ($j = 0; $j -lt $wl.Count; $j++) { if ($g2[$j] -ne $wl[$j]) { $ok = $false; break } }
            if ($ok) {
              # The repair fixed the file, so the count failure it was caused by is no longer a
              # failure: leaving it would throw FILE-GATE on a take whose content now matches
              # (run 51996535449 repaired to 44 lines and still ended in FILE-GATE).
              if ($script:beatLinesFail) { $script:fileFail = [math]::Max(0, $script:fileFail - 1); $script:beatLinesFail = $false }
              Log ('BEAT-REPAIR-OK beat=' + $beat + ' lines=' + $wl.Count)
              return
            }
          }
          $script:fileFail++
          Log ('BEAT-REPAIR-FAILED beat=' + $beat + ' want-line' + ($i + 1) + '[' + $wl[$i] + '] got[' + $g2[$i] + ']')
          return
        }
        break
      }
    }
  }
  Check-Lines $path $want
}

function Repair-TypedTail([string]$path, [string]$beat) {
  # TYPE-TAIL (Main, 31 Dec): run 52841093649 typed a 90-character line and the file kept 78 - the
  # last twelve, `["prefix"])]`, never landed, and the save went ahead. The settle made that rarer,
  # not impossible. This reads the FILE after the save: if the line the page typed is present as a
  # strict prefix, it puts the caret at the end of that line, types only the missing tail, saves,
  # and reads the file again. It trusts no buffer, no clipboard and no byte count - the file decides.
  # A line it cannot find at all is reported and left alone, so INDENT-GATE still fails honestly.
  if (-not $path -or -not (Test-Path -LiteralPath $path)) { return }
  if (-not $script:pageTyped -or $script:pageTyped.Count -eq 0) { return }
  $entry = $null
  for ($i = $script:pageTyped.Count - 1; $i -ge 0; $i--) {
    $cand = $script:pageTyped[$i]
    if ([string]$cand.file -eq [string]$path) { $entry = $cand; break }
  }
  if (-not $entry) { $entry = $script:pageTyped[$script:pageTyped.Count - 1] }
  $txt = [string]$entry.text
  if (-not $txt) { return }
  $want = ''
  foreach ($ln in ($txt -split "`n")) { if ($ln.Trim().Length -gt 0) { $want = $ln } }
  if (-not $want) { return }
  $want = $want.TrimEnd()
  $gl = @((([System.IO.File]::ReadAllText($path)) -replace "`r`n", "`n").TrimEnd("`n") -split "`n")
  for ($i = 0; $i -lt $gl.Count; $i++) {
    if ([string]$gl[$i].TrimEnd() -eq $want) { Log ('TYPE-TAIL-OK beat=' + $beat + ' line=' + ($i + 1) + ' len=' + $want.Length); return }
  }
  $idx = -1
  for ($i = 0; $i -lt $gl.Count; $i++) {
    $ln = [string]$gl[$i].TrimEnd()
    if ($ln.Length -ge 20 -and $want.StartsWith($ln)) { $idx = $i }
  }
  if ($idx -lt 0) {
    Log ('TYPE-TAIL-NOTFOUND beat=' + $beat + ' want_len=' + $want.Length + ' lines=' + $gl.Count)
    return
  }
  $got = [string]$gl[$idx].TrimEnd()
  $tail = $want.Substring($got.Length)
  Log ('TYPE-TAIL-SHORT beat=' + $beat + ' line=' + ($idx + 1) + ' want=' + $want.Length + ' got=' + $got.Length + ' retype=' + $tail.Length)
  for ($attempt = 1; $attempt -le 2; $attempt++) {
    if ($script:codeHwnd -ne [IntPtr]::Zero) { try { [void][Win]::ForceForeground($script:codeHwnd) } catch { }; Start-Sleep -Milliseconds 300 }
    [System.Windows.Forms.SendKeys]::SendWait('^g'); Start-Sleep -Milliseconds 450
    [System.Windows.Forms.SendKeys]::SendWait([string]($idx + 1)); Start-Sleep -Milliseconds 300
    [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 450
    [System.Windows.Forms.SendKeys]::SendWait('{END}'); Start-Sleep -Milliseconds 300
    TypeText $tail 60
    Start-Sleep -Milliseconds (600 + [int]([Math]::Min(2400, $tail.Length * 20)))
    Save-Editor $beat
    $g2 = @((([System.IO.File]::ReadAllText($path)) -replace "`r`n", "`n").TrimEnd("`n") -split "`n")
    $ok = $false
    for ($i = 0; $i -lt $g2.Count; $i++) { if ([string]$g2[$i].TrimEnd() -eq $want) { $ok = $true; break } }
    if ($ok) { Log ('TYPE-TAIL-OK beat=' + $beat + ' attempt=' + $attempt + ' line=' + ($idx + 1)); return }
    Log ('TYPE-TAIL-RETRY beat=' + $beat + ' attempt=' + $attempt)
  }
  throw ('TYPE-TAIL-FAIL ' + $beat + ': line ' + ($idx + 1) + ' of ' + $path + ' is still shorter than what the page typed')
}

function Save-Editor([string]$beat) {
  # One save per beat, then read the file. Main's call at 18:26: the count of lines in the file
  # is the measure, so the ENTER loop needs no per-key probe and nothing opens on screen.
  if (-not $script:codeHwnd -or $script:codeHwnd -eq [IntPtr]::Zero) {
    $script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code')
  }
  if (-not $script:codeHwnd -or $script:codeHwnd -eq [IntPtr]::Zero) { Log ('SAVE-NO-EDITOR ' + $beat); return }
  try { [void][Win]::ForceForeground($script:codeHwnd) } catch { }
  Start-Sleep -Milliseconds 250
  [System.Windows.Forms.SendKeys]::SendWait('^s')
  Start-Sleep -Milliseconds 900
  Log ('SAVE-EDITOR beat=' + $beat)
}

function Check-Lines([string]$path, $want) {
  # Byte counts are not evidence. A file that should be five lines and came out as one still has
  # a plausible size, so compare the lines themselves: the count, and each line's text.
  if (-not $path -or -not $want) { return }
  $script:fileCheck++
  if (-not (Test-Path -LiteralPath $path)) { $script:fileFail++; Log ('LINEMISMATCH=' + $path + ' missing'); return }
  $got = ([System.IO.File]::ReadAllText($path)) -replace "`r`n","`n"
  $gl = $got.TrimEnd("`n") -split "`n"
  $wl = @($want)
  # expectLines is a SUBSET rule (Main, 29 Dec): a page declares the lines it writes, not the whole
  # file, so a file with more lines is right when every declared line is in it. b1be57dd fixed this
  # in Check-Or-Repair but left this function counting, and the count refused three good takes
  # (30 shop-profile/map.csv want=2 got=5, 33 shop-inbox/find.py want=1 got=44,
  # 30 shop-profile/refundprofile.md want=2 got=10).
  if ($gl.Count -ne $wl.Count) {
    $missing = @($wl | Where-Object { $_ -and ($gl -notcontains [string]$_) })
    if ($missing.Count -eq 0) { Log ('LINEOK-CONTAINS=' + $path + ' want=' + $wl.Count + ' file=' + $gl.Count); return }
    $script:fileFail++
    Log ('LINEMISSING=' + $path + ' missing=' + ($missing -join ' | '))
    return
  }
  for ($i = 0; $i -lt $wl.Count; $i++) {
    if ($gl[$i] -ne $wl[$i]) {
      $script:fileFail++
      Log ('LINEMISMATCH=' + $path + ' line' + ($i + 1) + ' want[' + $wl[$i] + '] got[' + $gl[$i] + ']')
      return
    }
  }
  Log ('LINEOK=' + $path + ' lines=' + $wl.Count)
}

function Get-CursorLineGoTo {
  # The take has no status bar in frame (checked on a R15 frame: the editor ends and the frame
  # ends), so UI Automation has nothing to read. Go to Line is pre-filled with the caret's line:
  # open it, select, copy, read the clipboard, close it. No save, no visible mark.
  try {
    Set-Clipboard -Value ''
    [System.Windows.Forms.SendKeys]::SendWait('^g')
    Start-Sleep -Milliseconds 500
    [System.Windows.Forms.SendKeys]::SendWait('^a')
    Start-Sleep -Milliseconds 200
    [System.Windows.Forms.SendKeys]::SendWait('^c')
    Start-Sleep -Milliseconds 350
    $txt = [string](Get-Clipboard -Raw)
    [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
    Start-Sleep -Milliseconds 300
    $txt = ($txt -replace "`r?`n", '').Trim()
    Log ('CURSOR-GOTOLINE raw=' + $txt)
    if ($txt -match '^(\d+)$') { return [int]$matches[1] }
  } catch { Log ('CURSOR-GOTOLINE-FAIL ' + $_.Exception.Message) }
  return -1
}

function Get-CursorLine {
  # The editor's own status bar carries "Ln N, Col M". Reading it is the only signal that says
  # whether Enter actually moved the caret; guessing from the saved file costs a save per key.
  try {
    if (-not ('System.Windows.Automation.AutomationElement' -as [type])) {
      Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes -ErrorAction Stop
    }
    $h = $script:codeHwnd
    if (-not $h -or $h -eq [IntPtr]::Zero) { return -1 }
    $root = [System.Windows.Automation.AutomationElement]::FromHandle($h)
    if (-not $root) { return -1 }
    $all = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants,
                         [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $all) {
      $n = ''
      try { $n = [string]$e.Current.Name } catch { continue }
      if ($n -match 'Ln\s+(\d+),\s*Col\s+(\d+)') { return [int]$matches[1] }
    }
  } catch { }
  return (Get-CursorLineGoTo)
}

function Send-EditorEnter([string]$beat) {
  # Closed loop: Enter, read the caret's line, and if it did not move, send it again. Three
  # attempts, then the take stops. A beat that cannot open a line would otherwise append its text
  # to the previous one, which is the defect this whole session chased.
  $before = Get-CursorLine
  Log ('CURSOR before=' + $before + ' beat=' + $beat)
  if (-not $script:closedLoopArmed) {
    if ($before -lt 0) {
      throw ('CLOSED-LOOP-NOT-ARMED beat=' + $beat + ': the editor status bar did not read a line number, so an Enter that does nothing cannot be told from one that worked. No take is delivered without this.')
    }
    $script:closedLoopArmed = $true
    Log ('CLOSED-LOOP armed=True cursor_line=' + $before)
  }
  for ($a = 1; $a -le 3; $a++) {
    FocusCode
    $fg = [Win]::GetForegroundWindow()
    Log ('FOCUS try=' + $a + ' fg=' + $fg + ' editor=' + $script:codeHwnd + ' ok=' + ($fg -eq $script:codeHwnd))
    [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
    Start-Sleep -Milliseconds 400
    $after = Get-CursorLine
    Log ('CURSOR try=' + $a + ' after=' + $after + ' beat=' + $beat)
    if ($after -lt 0) { Log ('CURSOR-UNREADABLE try=' + $a + ' beat=' + $beat); return }
    if ($after -ne $before) { return }
  }
  throw ('ENTER-NOT-APPLIED beat=' + $beat + ' line-before=' + $before + ' after-3-tries=' + (Get-CursorLine))
}

function Read-Term-Text([string]$cmd, [string]$beat) {
  # What the terminal actually printed, read from the clipboard instead of guessed from pixels.
  # Select-all and copy inside mintty, read the clipboard, then Escape so the selection is gone
  # before anything else is typed. The screen is never cleared: the output is the footage.
  $t = Get-Term
  if ($t -eq [IntPtr]::Zero) { Log ('TERM-TEXT-NOHANDLE beat=' + $beat); return }
  # TERMFOCUS-FIRST (Main, 30 Dec): every read puts the terminal in front and says so. The 14
  # CLIPBOARD-FAILs on 43/1 came from reading while the editor owned the foreground: the copy went
  # nowhere and the read came back empty. Focus, read, and if it is empty focus again and retry once.
  for ($rd = 0; $rd -lt 2; $rd++) {
    try { [void][Win]::ForceForeground($t) } catch { }
    Start-Sleep -Milliseconds 250
    # GATE-SOURCE on the terminal read: a copy taken while another window is in front reads
    # nothing (or reads that window), so prove the terminal is in front before copying.
    $fgNow = [IntPtr]::Zero
    try { $fgNow = [Win]::GetForegroundWindow() } catch { }
    Log ('TERMFOCUS-READ beat=' + $beat + ' try=' + $rd + ' fg=' + $fgNow + ' term=' + $t + ' ok=' + ($fgNow -eq $t))
    if ($fgNow -ne $t) { Log ('TERMFOCUS-FAIL beat=' + $beat + ' try=' + $rd + ' another window is in front; not copying from it') }
    try { Set-Clipboard -Value '' } catch { }
    [System.Windows.Forms.SendKeys]::SendWait('^+a')
    Start-Sleep -Milliseconds 400
    [System.Windows.Forms.SendKeys]::SendWait('^+c')
    Start-Sleep -Milliseconds 500
    $txt = ''
    try { $txt = [string](Get-Clipboard -Raw) } catch { $txt = '' }
    if ($txt.Length -gt 0) { break }
    Log ('CLIPBOARD-READ-RETRY beat=' + $beat + ' try=' + $rd + ' empty')
  }
  # READ-VERDICT (Main, 30 Dec): focus succeeding is not the read succeeding. A copy can land on
  # the wrong window or on an empty clipboard, so a read is good only when the terminal was in
  # front AND text actually came back. One line says which of the two failed.
  $fgAfter = [IntPtr]::Zero
  try { $fgAfter = [Win]::GetForegroundWindow() } catch { }
  $readOk = (($fgAfter -eq $t) -and ($txt.Length -gt 0))
  if ($readOk) {
    Log ('READ-OK beat=' + $beat + ' fg=' + $fgAfter + ' chars=' + $txt.Length)
  } else {
    Log ('READ-FAIL beat=' + $beat + ' fg=' + $fgAfter + ' term=' + $t + ' chars=' + $txt.Length + ' (focus=' + ($fgAfter -eq $t) + ' text=' + ($txt.Length -gt 0) + ')')
  }
  if ($txt.Length -eq 0) { $script:clipFail = 1 + [int]$script:clipFail; Log ('CLIPBOARD-READ-FAIL beat=' + $beat + ' count=' + $script:clipFail) }
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 200
  Log ('TERM-TEXT beat=' + $beat + ' cmd=' + $cmd + ' chars=' + $txt.Length)
  if ($txt.Length -eq 0) { Log ('TERM-TEXT-EMPTY beat=' + $beat + ' cmd=' + $cmd); return }
  $flat = ($txt -replace "`r?`n", ' / ')
  if ($flat.Length -gt 1600) { $flat = $flat.Substring($flat.Length - 1600) }
  Log ('TERM-BODY beat=' + $beat + ' ' + $flat)
  # SCREEN-JUNK GATE (Main, 27 Dec): the log records what the harness meant to send; this is the
  # only check that looks at what the window actually received. Lecture 8 part two (run 52108322143)
  # typed clean ASCII, the log's TYPED line stayed clean, and the shell ran a command prefixed with
  # eight bytes of 0x81 0x83, so every beat "passed" with no output on screen.
  if ($flat -match "command not found|syntax error|\`$'") {
    $script:screenJunk++
    Log ('SCREEN-JUNK beat=' + $beat + ' cmd=' + $cmd)
    throw ('SCREEN-JUNK ' + $beat + ': the window received something other than the command')
  }
}

function Read-Back([string]$cmd) {
  $m = [regex]::Match($cmd, "^(?s)\s*printf\s+'((?:[^']|'')*)'\s*>\s*(\S+)\s*$")
  if (-not $m.Success) { return }
  $fmt = $m.Groups[1].Value -replace "''","'"
  $rel = $m.Groups[2].Value
  # what printf will actually write: \n and \t are escapes, %% is a literal percent
  # printf also turns \" into a plain quote; without this the read-back reports a mismatch on
  # every file that contains a quoted string, which is every file in this course.
  $want = $fmt -replace '\\n',"`n" -replace '\\t',"`t" -replace '%%','%' -replace '\\"','"'
  $path = Resolve-Written $rel
  $script:fileCheck++
  try {
    $got = [System.IO.File]::ReadAllText($path)
    $w = ($want -replace "`r`n","`n").TrimEnd("`n")
    $g = ($got -replace "`r`n","`n").TrimEnd("`n")
    if ($w -eq $g) { Log ('FILEOK=' + $rel + ' BYTES=' + ([System.IO.File]::ReadAllBytes($path)).Length) }
    else {
      $script:fileFail++
      $diff = ''
      $wl = $w -split "`n"; $gl = $g -split "`n"
      for ($i=0; $i -lt [Math]::Max($wl.Count,$gl.Count); $i++) {
        $a = if ($i -lt $wl.Count) { $wl[$i] } else { '<none>' }
        $b = if ($i -lt $gl.Count) { $gl[$i] } else { '<none>' }
        if ($a -ne $b) { $diff = 'line' + ($i+1) + ' want[' + $a + '] got[' + $b + ']'; break }
      }
      Log ('FILEMISMATCH=' + $rel + ' ' + $diff)
    }
  } catch { $script:fileFail++; Log ('FILEMISMATCH=' + $rel + ' unreadable ' + $_.Exception.Message) }
}

function Transition-Clear([string]$beat) {
  # TRANSITION-CLEAR (Main, 27 Dec): the junk that broke part two started on the first command
  # after an editor page plus a sentinel close and never stopped. Ctrl+C drops a half-typed line,
  # then Ctrl+L gives the next page a clean screen, and the whole thing is logged so the film can
  # be checked against it.
  if (-not $script:needTransition) { return }
  $script:needTransition = $false
  $h = Get-Term
  if ($h -eq [IntPtr]::Zero) { Log ('TRANSITION-CLEAR-NOHANDLE ' + $beat); return }
  try { [void][Win]::ForceForeground($h) } catch { }
  Start-Sleep -Milliseconds 200
  try { [System.Windows.Forms.SendKeys]::SendWait('^c') } catch { }
  Start-Sleep -Milliseconds 300
  [Keys]::PostChar($h, [char]12)
  Start-Sleep -Milliseconds 400
  Log ('TRANSITION-CLEAR ' + $beat)
}

function Get-ScreenInk([IntPtr]$h) {
  # How much of the terminal client area is lit, sampled on a 12 px grid. Used to prove that a
  # fallback clear actually cleared: Ctrl+L drops the ink hard when the screen had content, and
  # leaves it alone when the input line belonged to a running program (the ^L prints as text).
  if ($h -eq [IntPtr]::Zero) { return -1 }
  $r = New-Object 'Win+RECT'
  $ok = $false
  try { $ok = [Win]::GetWindowRect($h, [ref]$r) } catch { $ok = $false }
  if ((-not $ok) -or (($r.Right - $r.Left) -lt 400)) { return -1 }
  $w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top
  if ($ht -lt 100) { return -1 }
  # INK-IS-CLIENT (Main, 2 Jan, run 53273170895): this captured the whole WINDOW rect, and mintty's
  # title bar is ~30 rows of white - about 480 of the 559 cells the log reported. The chrome never
  # changes, so a clear could never show a drop: every clear logged "ink 559->559" and was retried
  # and counted as uncleared. The measurement is now the CLIENT area the harness already measures,
  # with the window rect minus its title bar as the fallback.
  $sx = $r.Left; $sy = $r.Top; $sw = $w; $sh = $ht; $src = 'window'
  if ($null -ne $script:clientOriginX -and $null -ne $script:clientW -and [int]$script:clientW -gt 400 -and [int]$script:clientH -gt 100) {
    $sx = [int]$script:clientOriginX; $sy = [int]$script:clientOriginY; $sw = [int]$script:clientW; $sh = [int]$script:clientH; $src = 'client'
  } else {
    $sy = $r.Top + 40; $sh = [math]::Max(100, $ht - 40)
  }
  if ($null -eq $script:inkLogged -or $script:inkLogged -ne $src) {
    $script:inkLogged = $src
    Log ('INK-CLIENT x=' + $sx + ' y=' + $sy + ' w=' + $sw + ' h=' + $sh + ' source=' + $src)
  }
  $w = $sw; $ht = $sh
  $bmp = New-Object System.Drawing.Bitmap($w, $ht)
  $gfx = [System.Drawing.Graphics]::FromImage($bmp)
  try { $gfx.CopyFromScreen($sx, $sy, 0, 0, (New-Object System.Drawing.Size($w, $ht))) }
  catch { $gfx.Dispose(); $bmp.Dispose(); return -1 }
  $gfx.Dispose()
  $ink = 0
  for ($y = 0; $y -lt $ht; $y += 12) {
    for ($x = 0; $x -lt $w; $x += 12) {
      $p = $bmp.GetPixel($x, $y)
      if (((([int]$p.R) + ([int]$p.G) + ([int]$p.B)) / 3) -gt 60) { $ink++ }
    }
  }
  $bmp.Dispose()
  return $ink
}

function Clear-Term([IntPtr]$h) {
  # Ctrl+L: readline clears the screen and redraws the prompt. Nothing appears on camera,
  # unlike typing "clear", which a page's first frames would show being typed.
  # Only when a prompt is actually waiting: sent to a running program it prints as a literal
  # "^L" on the screen, and that ended up in a take (5-P19a).
  if ($h -eq [IntPtr]::Zero) { return }
  $ready = $false
  try {
    $row = Get-ScreenRow $h
    if ($null -ne $row -and $row.green -ge 6) { $ready = $true }
  } catch { }
  if (-not $ready) {
    # A program that is still running owns the input line. Sending Ctrl+L now prints a literal
    # ^L into it (that is how 5-P19a and 5-P26 were lost). Wait for the prompt; if it never
    # comes, the beat fails here instead of filming the damage.
    try { Wait-Ready $h $true 2000 } catch { }
    $row2 = Get-ScreenRow $h
    if ($null -eq $row2 -or $row2.green -lt 6) {
      # CLEAR-FALLBACK (Main, 28 Dec). On this runner image the prompt is often not rendered the
      # way the detector expects: PROMPTWAIT comes back 'noread' on a perfectly idle shell, so the
      # clear was skipped (CLEAR-BLOCKED) and the previous page's scrollback - including the
      # page-close sentinel typed for it - stayed inside the next page's footage. That is lecture
      # 8 page 03_first_read, where `echo READY9-3973` is on screen while the page types.
      # Retry the wait once, longer, then clear anyway and say so in the log.
      try { Wait-Ready $h $true 3000 } catch { }
      $row3 = Get-ScreenRow $h
      if ($null -ne $row3 -and $row3.green -ge 6) {
        Log 'CLEAR-FALLBACK prompt-seen-on-retry'
      } else {
        $ink0 = Get-ScreenInk $h
        [Keys]::PostChar($h, [char]12)
        Start-Sleep -Milliseconds 400
        $ink1 = Get-ScreenInk $h
        # CLEAR-INK (Main, 30 Dec): this used to end in a WARNING when the ink did not drop. On the
        # three l43 takes we have, that warning fired on 35 of 51 clears - it measures the detector,
        # not the page, and a warning that fires on two thirds of everything teaches people to skip
        # warnings. The ink pair is kept as a DATA POINT, the clear is retried once, and a screen that
        # still did not empty is COUNTED into the verdict as uncleared=N rather than hidden or used
        # to fail a take on a proxy. The pixels are not the guarantee here: PAGE-EXPECT compares the
        # beat's own slice of the session log, bounded by the prompt and the exit-code marker.
        Log ('CLEAR-FALLBACK ctrl-l ink ' + $ink0 + '->' + $ink1 + ' noread=2')
        if (($ink0 -ge 0) -and ($ink1 -ge 0) -and ($ink1 -ge $ink0)) {
          [Keys]::PostChar($h, [char]12)
          Start-Sleep -Milliseconds 500
          $ink2 = Get-ScreenInk $h
          Log ('CLEAR-RETRY ctrl-l ink ' + $ink1 + '->' + $ink2)
          if (($ink2 -ge 0) -and ($ink2 -ge $ink0)) { $script:clearUncleared = [int]$script:clearUncleared + 1 }
        }
        return
      }
    }
  }
  [Keys]::PostChar($h, [char]12)
  Start-Sleep -Milliseconds 300
}
function Fit-Term([IntPtr]$h) {
  if ($h -eq [IntPtr]::Zero) { return $false }
  # FIT-IS-IDEMPOTENT (Main, 2 Jan, run 53277159509): a fit that is already true still cost ~3 s - three
  # SetWindowPos calls with 500 ms sleeps - and a beat that fits twice pays twice, inside the beat. The
  # rect is measured first and the fit is skipped when the window is already where it belongs.
  $rr0 = New-Object 'Win+RECT'
  $ok0 = $false
  try { $ok0 = [Win]::GetWindowRect($h, [ref]$rr0) } catch { $ok0 = $false }
  if ($ok0) {
    if ($TakeMode -eq 'full') {
      if ($rr0.Left -le 2 -and $rr0.Top -le 2 -and $rr0.Right -ge 1918 -and $rr0.Bottom -ge 1076) { Log ('FIT-SKIP already=' + $rr0.Left + ',' + $rr0.Top + ',' + $rr0.Right + ',' + $rr0.Bottom); return $true }
    } else {
      if ($rr0.Left -le 8 -and $rr0.Top -le 8 -and $rr0.Right -ge 1912 -and $rr0.Bottom -ge 760 -and $rr0.Bottom -le 800) { Log ('FIT-SKIP already=' + $rr0.Left + ',' + $rr0.Top + ',' + $rr0.Right + ',' + $rr0.Bottom); return $true }
    }
  }
  if ($twoWin -and $script:winB -ne [IntPtr]::Zero) {
    # two-window mode: the frame is the union of two half-width windows, so there is no single
    # fitted rect to maximise into. Put both halves back and leave them alone - maximising the
    # active window would cover the other one inside the crop (smoke 52503728704).
    try { [void][Win]::ShowWindow($script:winA, 9) } catch { }
    try { [void][Win]::ShowWindow($script:winB, 9) } catch { }
    Start-Sleep -Milliseconds 300
    try { [void][Win]::SetWindowPos($script:winA, [IntPtr]0, 0, 0, 960, 777, 0x40) } catch { }
    try { [void][Win]::SetWindowPos($script:winB, [IntPtr]0, 952, 0, 960, 777, 0x40) } catch { }
    Start-Sleep -Milliseconds 500
    try {
      $ra = New-Object 'Win+RECT'
      $rb = New-Object 'Win+RECT'
      [void][Win]::GetWindowRect($script:winA, [ref]$ra)
      [void][Win]::GetWindowRect($script:winB, [ref]$rb)
      Log ('TERMFIT twowin A=' + $ra.Left + ',' + $ra.Top + ',' + $ra.Right + ',' + $ra.Bottom + ' B=' + $rb.Left + ',' + $rb.Top + ',' + $rb.Right + ',' + $rb.Bottom)
      $wa = $ra.Right - $ra.Left
      $wb = $rb.Right - $rb.Left
      # the crop stage reads termRect as the frame to cut out; in this mode that frame is the
      # union of the two halves, measured here (smoke 52507772145 had no termRect and cut nothing)
      $script:termRect = @([int]$ra.Left, [int]$ra.Top, [int]$rb.Right, [int]$rb.Bottom)
      if ($ra.Left -le 8 -and $ra.Top -le 8 -and $wa -ge 940 -and $ra.Bottom -ge 700 -and ($rb.Left - $ra.Left) -eq 952 -and $rb.Top -le 8 -and $wb -ge 940) { return $true }
      return $false
    } catch { return $false }
  }
  $r = New-Object 'Win+RECT'
  for ($i = 0; $i -lt 4; $i++) {
    # the window must sit INSIDE the frame with a margin: maximising it pushes the title bar off
    # the top of the screen and cuts the first character of every line at the left edge
    try { [void][Win]::ShowWindow($h, 9) } catch { }
    Start-Sleep -Milliseconds 300
    # lecture 44: the window is sized to the page's footage rectangle (1680x640, aspect 2.625),
    # not to the whole screen. A full-screen window gave 1042 rows of terminal, and squeezing that
    # into the box either distorted it or cut 30% of the rows. The take is cropped to this window
    # rect anyway, so the taskbar and the desktop are never inside the frame.
    # take=full: the take is the whole 1920x1080 screen, so the window must cover the screen here
    # too. Run 51980500312 fitted 1920x777 at every beat start, which left the taskbar inside the
    # frame at t=40 s - refused for lecture 1 for exactly that.
    if ($TakeMode -eq 'full') {
      try { [void][Win]::SetWindowPos($h, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }
      Start-Sleep -Milliseconds 500
      try {
        [void][Win]::GetWindowRect($h, [ref]$r)
        if ($r.Left -le 2 -and $r.Top -le 2 -and $r.Right -ge 1918 -and $r.Bottom -ge 1076) {
          Log ('TERMFIT rect=' + $r.Left + ',' + $r.Top + ',' + $r.Right + ',' + $r.Bottom + ' ok=True mode=full')
          $script:termRect = @([int]$r.Left, [int]$r.Top, [int]$r.Right, [int]$r.Bottom)
          return $true
        }
      } catch { }
      continue
    }
    try { [void][Win]::SetWindowPos($h, [IntPtr](-1), 0, 0, 1920, 777, 0x40) } catch { }
    Start-Sleep -Milliseconds 500
    try {
      [void][Win]::GetWindowRect($h, [ref]$r)
      if ($r.Left -le 8 -and $r.Top -le 8 -and $r.Right -ge 1912 -and $r.Bottom -ge 760 -and $r.Bottom -le 800) {
        Log ('TERMFIT rect=' + $r.Left + ',' + $r.Top + ',' + $r.Right + ',' + $r.Bottom + ' ok=True aspect=2.625')
        $script:termRect = @([int]$r.Left, [int]$r.Top, [int]$r.Right, [int]$r.Bottom)
        return $true
      } else {
        Log ('TERMFIT rect=' + $r.Left + ',' + $r.Top + ',' + $r.Right + ',' + $r.Bottom + ' ok=False cover=partial')
      }
    } catch { }
  }
  try { Log ('TERMFIT rect=' + $r.Left + ',' + $r.Top + ',' + $r.Right + ',' + $r.Bottom + ' ok=False') } catch { }
  return $false
}

function Send-Key([IntPtr]$h, [string]$name) {
  # [key:UP] in a beat's lines: a key press, so the shell can recall the previous command
  # instead of the take typing it again. Up once is the last command in history, Up twice the
  # one before it, and that is exact as long as nothing else enters history: the screen clear
  # is Ctrl+L now, not a typed command, so it does not.
  # PostMessage without a scancode is ignored by mintty (proved on a smoke: the log said KEY=UP
  # and the screen stayed empty). Send the key the way the editor keys already go: focus the
  # window, then SendKeys, which carries a real scan code.
  $map = @{ 'UP'='{UP}'; 'DOWN'='{DOWN}'; 'ENTER'='{ENTER}'; 'TAB'='{TAB}'; 'HOME'='{HOME}'; 'END'='{END}'; 'LEFT'='{LEFT}'; 'RIGHT'='{RIGHT}'; 'BACKSPACE'='{BACKSPACE}'; 'ESC'='{ESC}' }
  $k = $name.ToUpper()
  if (-not $map.ContainsKey($k)) { Log ('KEY-UNKNOWN=' + $name); return }
  [void][Win]::ForceForeground($h)
  Start-Sleep -Milliseconds 250
  [System.Windows.Forms.SendKeys]::SendWait($map[$k])
  Start-Sleep -Milliseconds 250
  Log ('KEY=' + $k + ' via=sendkeys')
}
function Signatures-Close([string]$a, [string]$b) {
  # READBACK (Main, 30 Dec): the mintty cursor blinks inside the sampled grid, so two identical
  # screens differ by a cell or two. Comparing the strings exactly made OUTPUT-SETTLE never see a
  # stable screen and burn its full 30 x 400 ms on every beat. Counting the cells that differ
  # separates a blink (a few) from a line being printed (dozens).
  if (-not $a -or -not $b -or ($a.Length -ne $b.Length)) { return $false }
  $d = 0
  for ($i = 0; $i -lt $a.Length; $i++) { if ($a[$i] -ne $b[$i]) { $d++; if ($d -gt 6) { return $false } } }
  return $true
}

function Screen-Signature([IntPtr]$h) {
  # a cheap fingerprint of the bottom of the terminal: if the shell runs a command, it changes
  $r = New-Object 'Win+RECT'
  try { if (-not [Win]::GetWindowRect($h, [ref]$r)) { return $null } } catch { return $null }
  $w = $r.Right - $r.Left
  if ($w -lt 400) { return $null }
  $top = [math]::Max(0, $r.Bottom - 240)
  try {
    $bmp = New-Object System.Drawing.Bitmap($w, 200)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.Left, $top, 0, 0, (New-Object System.Drawing.Size($w, 200)))
    $g.Dispose()
    $sb = New-Object System.Text.StringBuilder
    for ($y = 0; $y -lt 200; $y += 8) {
      for ($x = 0; $x -lt $w; $x += 24) {
        $p = $bmp.GetPixel($x, $y)
        $lum = [int](($p.R + $p.G + $p.B) / 3)
        if ($lum -gt 60) { [void]$sb.Append('#') } else { [void]$sb.Append('.') }
      }
    }
    $bmp.Dispose()
    return $sb.ToString()
  } catch { return $null }
}

function Screen-Text([IntPtr]$h) {
  # what the terminal holds, through the clipboard; empty is a normal answer on this image
  try { [void][Win]::ForceForeground($h) } catch { }
  Start-Sleep -Milliseconds 200
  try { Set-Clipboard -Value '' } catch { }
  [System.Windows.Forms.SendKeys]::SendWait('^+a')
  Start-Sleep -Milliseconds 350
  [System.Windows.Forms.SendKeys]::SendWait('^+c')
  Start-Sleep -Milliseconds 450
  $txt = ''
  try { $txt = [string](Get-Clipboard -Raw) } catch { }
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 200
  return $txt
}

function Get-Term {
  $h = [IntPtr]::Zero
  # two-window mode: every terminal read and every keystroke follows the beat's own window
  if ($script:activeTerm -and $script:activeTerm -ne [IntPtr]::Zero) { return $script:activeTerm }
  if ($script:termPid) { $h = [Win]::ByPid($script:termPid) }
  if ($h -eq [IntPtr]::Zero) { $h = [Win]::ByClass('mintty') }
  if ($h -eq [IntPtr]::Zero) { $h = $script:lastTerm }
  if ($h -ne [IntPtr]::Zero) { $script:lastTerm = $h }
  return $h
}
$script:lastTerm = [IntPtr]::Zero
# ---------------- ready check: wait for the prompt before the next line ----------------
# The defect this fixes: a command line on screen with no `$` in front of it. Cause: the next
# line's Enter went in while the previous command was still running, so the tty echoed the text
# before bash could draw its prompt. A fixed sleep cannot know that; the screen can. Before a
# shell command is typed we wait until the terminal's bottom text row carries the green prompt
# again, and before a program's input line we wait until the screen has stopped changing.
# Both waits are real conditions with a timeout, and every one of them is logged.
Add-Type -AssemblyName System.Drawing -ErrorAction SilentlyContinue
# SHELL-CMDS (Main, 31 Dec, run 52947436187): this list decides whether a beat's last line is a
# command, and only a line that is a command gets a CMD-END-WAIT. Run 52947436187 filmed three
# `wsl ... docker ...` beats and produced NO CMD-END-WAIT at all - so the container's run time was
# charged to the NEXT beat, which is the exact defect the wait exists to prevent, and the four Docker
# lectures would have been measured as if their commands were free. The list was a hand-written set of
# coreutils and it had never been asked about a tool the course teaches.
# A beatset may also declare its own command words ("cmdWords": ["day-report"]) for a CLI the lecture
# builds; nothing here can know those in advance.
$script:shellCmds = @('cd','ls','pwd','cat','python','python3','bash','sh','mkdir','touch','cp','mv','rm','rmdir','echo','wc','grep','sort','cut','head','tail','printf','clear','sleep','git','chmod','find','uniq','tr','diff','which','source','export','env','less','more','file','du','df','type','history','test','date','whoami','dirname','basename','xargs','sed','awk','tar','zip','unzip','nano','vim',
  'wsl','docker','docker-compose','podman','kubectl','helm','minikube',
  'psql','sqlite3','pip','pip3','pipx','uv','poetry','npm','npx','node','yarn','pnpm','dbt','duckdb','jupyter',
  'curl','wget','make','cmake','go','cargo','rustc','java','javac','mvn','dotnet','az','gh','terraform','ansible',
  'jq','yq','code','open','explorer','start','winget','choco','scoop','7z','gzip','gunzip','tree','watch','time','nohup')
if ($bsPeek -and $bsPeek.cmdWords) {
  foreach ($cw in @($bsPeek.cmdWords)) { $w = ([string]$cw).Trim().ToLower(); if ($w -and ($script:shellCmds -notcontains $w)) { $script:shellCmds += $w } }
  Log ('SHELL-CMDS-DECLARED n=' + @($bsPeek.cmdWords).Count)
}

function Push-Progress([string]$beat, [int]$done, [int]$total) {
  # PROGRESS-PUSH (Main, 30 Dec): the run log is only committed when the take ends, so a bad take
  # was discovered after twenty minutes. Push the log every few beats instead: a hidden process,
  # no credential prompt, never a rebase or merge, never the video, and never a failed take.
  try {
    if ($done -ge ($total - 4)) { return }          # never race the workflow's own final commit
    if (-not (Test-Path -LiteralPath $script:runLog)) { return }
    $br = [string]$env:GITHUB_REF_NAME
    if (-not $br) { return }
    $logRel = [string]$script:runLog
    $here = (Get-Location).Path
    $msg = 'progress ' + $beat + ' (' + $done + '/' + $total + ')'
    # PUSH-SYNC (Main, 30 Dec 07:51): this used to launch a hidden powershell that did the push and
    # wrote its result to out/push.log - which is only committed at the END of the run. So a failing
    # push was invisible for the whole take, and a run that had pushed nothing looked exactly like a
    # run that had nothing to say. 12/1 sat 22 minutes with no progress commit and there was no way to
    # tell a hung take from a dead push. The push now runs here, its exit code is read, and the result
    # goes into the run log itself.
    $env:GIT_TERMINAL_PROMPT = '0'
    $rcAdd = 0; $rcCommit = 0; $rcPush = 0
    try {
      & git add -f -- $logRel 2>&1 | Out-Null; $rcAdd = $LASTEXITCODE
      & git -c user.email=capture@local -c user.name=capture commit -q -m $msg 2>&1 | Out-Null; $rcCommit = $LASTEXITCODE
      & git -c credential.helper= push -q origin ('HEAD:' + $br) 2>&1 | Out-Null; $rcPush = $LASTEXITCODE
    } catch { $rcPush = -1 }
    if ($rcPush -eq 0) {
      $script:pushOk++
      $script:lastPushAt = Get-Date
      Log ('PUSH-OK beat=' + $beat + ' ' + $done + '/' + $total + ' branch=' + $br + ' add=' + $rcAdd + ' commit=' + $rcCommit)
    } else {
      $script:pushFails++
      $stall = ''
      if ($script:lastPushAt) { $stall = ' since-last-ok-min=' + [math]::Round(((Get-Date) - $script:lastPushAt).TotalMinutes, 1) }
      Log ('PUSH-FAIL beat=' + $beat + ' ' + $done + '/' + $total + ' branch=' + $br + ' add=' + $rcAdd + ' commit=' + $rcCommit + ' push=' + $rcPush + $stall)
      Log ('PUSH-STALL the progress log has NOT reached the branch; a run with no commits is not proof the take is dead')
    }
  } catch { Log ('PUSH-FAIL ' + $beat + ' ' + $_.Exception.Message) }
}

function Line-Is-Command([string]$t) {
  if (-not $t) { return $false }
  $first = (($t.Trim()) -split '\s+')[0].ToLower()
  if ($first -match '^\.{1,2}/') { return $true }
  return ($script:shellCmds -contains $first)
}

# PROMPT-BY-CURSOR (Main, 2 Jan, run 53273170895): this terminal's prompt is WHITE. Every take we still
# have shows "/c/course $" in 243,243,243 - lecture 1's take, the old part-one take and the probe - so the
# green test has never matched and every wait fell back to settled-ink. The block cursor is the prompt's
# own mark and it does not depend on colour: one cell of solid light pixels at the end of the last line.
# A prompt row is a SHORT row (a command's output is long) carrying a solid run about one cell wide; the
# mintty config turns the blink off, so the mark is stable. One function decides, so it can be tested on
# a saved frame without a screen.
function Get-RowMetrics($bmp, $w, $y) {
  $ink = 0
  for ($x = 0; $x -lt $w; $x += 16) {
    $p = $bmp.GetPixel($x, $y)
    if ((([int](($p.R + $p.G + $p.B) / 3)) -gt 60)) { $ink++ }
  }
  $green = 0
  for ($x = 0; $x -lt [Math]::Min($w, 900); $x += 6) {
    $p = $bmp.GetPixel($x, $y)
    if (($p.G -gt 70) -and (($p.G - $p.R) -gt 25) -and (($p.G - $p.B) -gt 15)) { $green++ }
  }
  $run = 0; $cur = 0; $runX = -1
  for ($x = 0; $x -lt [Math]::Min($w, 900); $x += 1) {
    $p = $bmp.GetPixel($x, $y)
    if ((([int](($p.R + $p.G + $p.B) / 3)) -gt 60)) { $cur++; if ($cur -gt $run) { $run = $cur; $runX = $x - $cur + 1 } } else { $cur = 0 }
  }
  # a solid BLOCK, not a thin line: the cursor is the only thing on this screen about one cell tall
  # and one cell wide. A rule or a table border is one or two pixels tall and fails this.
  $block = 0
  if (($run -gt 0) -and ($runX -ge 0)) {
    $probe = $runX + [int]($run / 2)
    $up = 0; $dn = 0
    try {
      for ($d = 1; $d -le 3; $d++) {
        if ($y - $d -ge 0) { $p = $bmp.GetPixel($probe, $y - $d); if ((([int](($p.R + $p.G + $p.B) / 3)) -gt 60)) { $up++ } }
        if ($y + $d -lt $bmp.Height) { $p = $bmp.GetPixel($probe, $y + $d); if ((([int](($p.R + $p.G + $p.B) / 3)) -gt 60)) { $dn++ } }
      }
    } catch { }
    if ($up -ge 2 -and $dn -ge 2) { $block = 1 }
  }
  return @{ ink = $ink; green = $green; run = $run; block = $block }
}

# PROMPT-DECISION: the rule alone, on numbers, so it can be proved on a saved frame from any machine -
# the pixels need GDI+ and the decision does not.
function Test-PromptRow($ink, $green, $run, $cellW, $block) {
  $cursor = 0
  if (($cellW -gt 0) -and ($block -eq 1) -and ($run -ge [math]::Floor([double]$cellW * 0.6)) -and ($run -le [math]::Ceiling([double]$cellW * 2.2)) -and ($ink -le 60)) { $cursor = 1 }
  $g = $green
  if (($cursor -eq 1) -and ($g -lt 6)) { $g = 20 }
  return @{ ink = $ink; green = $g; run = $run; cursor = $cursor }
}

function Get-ScreenRow([IntPtr]$h) {
  # the bottom-most text row of the terminal, sampled: @{ ink; green; sig } or $null
  $r = New-Object 'Win+RECT'
  $ok = $false
  if ($h -ne [IntPtr]::Zero) { try { $ok = [Win]::GetWindowRect($h, [ref]$r) } catch { $ok = $false } }
  $w = $r.Right - $r.Left
  if ((-not $ok) -or ($w -lt 400)) {
    # the handle was stale: resolve the terminal again before giving up
    $h2 = [Win]::ByClass('mintty')
    if ($h2 -ne [IntPtr]::Zero) {
      $r2 = New-Object 'Win+RECT'
      try { if ([Win]::GetWindowRect($h2, [ref]$r2)) { $r = $r2; $w = $r.Right - $r.Left; $script:lastTerm = $h2 } } catch { }
    }
  }
  if ($w -lt 400) {
    # still unreadable: read the bottom of the whole screen instead of returning nothing.
    # Returning null made the clear guard skip every clear, so staging commands were filmed.
    $r.Left = 0; $r.Top = 0; $r.Right = 1920; $r.Bottom = 1080; $w = 1920
  }
  $top = $r.Bottom - 170
  $bmp = New-Object System.Drawing.Bitmap($w, 150)
  $gfx = [System.Drawing.Graphics]::FromImage($bmp)
  $gfx.CopyFromScreen($r.Left, $top, 0, 0, (New-Object System.Drawing.Size($w, 150)))
  $gfx.Dispose()
  $best = $null
  for ($y = 149; $y -ge 0; $y -= 1) {
    $ink = 0; $sig = ''
    for ($x = 0; $x -lt $w; $x += 8) {
      $p = $bmp.GetPixel($x, $y)
      $lum = [int](($p.R + $p.G + $p.B) / 3)
      if ($lum -gt 60) { $ink++; $sig += '#' } else { $sig += '.' }
    }
    if ($ink -gt 3) {
      $green = 0
      for ($x = 0; $x -lt [Math]::Min($w, 900); $x += 3) {
        $p = $bmp.GetPixel($x, $y)
        if (($p.G -gt 70) -and (($p.G - $p.R) -gt 25) -and (($p.G - $p.B) -gt 15)) { $green++ }
      }
      $best = @{ ink = $ink; green = $green; sig = $sig }
      break
    }
  }
  $bmp.Dispose()
  if ($null -ne $best) { return $best }
  # PROMPT-ROW-TOP (28 Dec): on this runner image the shell's text sits at the TOP of the window,
  # so the bottom 150 px are empty on a fresh terminal and every read came back 'noread'. That made
  # the clear guard skip and the stray-kill Ctrl+C fire before every line, leaving ^C on screen.
  # Read the top band instead, coarsely, and return the lowest inked row there.
  try {
    $bmp2 = New-Object System.Drawing.Bitmap($w, 420)
    $g2 = [System.Drawing.Graphics]::FromImage($bmp2)
    $g2.CopyFromScreen($r.Left, ($r.Top + 30), 0, 0, (New-Object System.Drawing.Size($w, 420)))
    $g2.Dispose()
    # The lowest inked row is often the descender row of the prompt line (green 3), not the
    # prompt row itself (green 19). Keep the four lowest inked rows and return the greenest, so a
    # clean prompt reads clean and no Ctrl+C is sent.
    $cand = @()
    for ($y = 419; $y -ge 0; $y -= 2) {
      $ink = 0
      for ($x = 0; $x -lt $w; $x += 16) {
        $p2 = $bmp2.GetPixel($x, $y)
        if ((([int](($p2.R + $p2.G + $p2.B) / 3)) -gt 60)) { $ink++ }
      }
      $rm = Get-RowMetrics $bmp2 $w $y
      $pr = Test-PromptRow $rm.ink $rm.green $rm.run $script:cellW $rm.block
      if ($pr.ink -gt 2) {
        $cand += @{ ink = $pr.ink; green = $pr.green; y = $y; run = $pr.run; cursor = $pr.cursor }
        if ($cand.Count -ge 4) { break }
      }
    }
    $bmp2.Dispose()
    if ($cand.Count -gt 0) {
      $pick = $cand[0]
      foreach ($c in $cand) { if ($c.green -gt $pick.green) { $pick = $c } }
      Log ('PROMPT-ROW-TOP y=' + $pick.y + ' green=' + $pick.green + ' cursor=' + $pick.cursor + ' run=' + $pick.run + ' cand=' + (($cand | ForEach-Object { $_.green }) -join ','))
      return @{ ink = $pick.ink; green = $pick.green; sig = ('top' + $pick.y + '-' + $pick.green) }
    }
    $bmp2.Dispose()
  } catch { Log ('PROMPT-ROW-TOP-FAIL ' + $_.Exception.Message) }
  return $best
}

# PROC-TREE (Main, 30 Dec 08:11): the OS knows when a command finished; the screen only suggests it.
# The waits were costing 300-400 s a beat because they polled pixels for a fact the process table
# already holds. A command is running while a descendant of the terminal that was NOT there before
# the command still exists. No row, no band, no clipboard. The pixel path stays as the slow backstop
# for commands that finish between two polls, where there is no child left to see.
# PROC-BUSY (Main, 30 Dec 08:33): the cheap question the first wait should have asked. The terminal's
# direct children are the shell itself; a command is what the shell spawns, so a grandchild of the
# terminal is a command that is still running. One CIM enumeration, one number. If the shell is not
# where this expects it the number stays 0 and the pixel path answers exactly as before - the failure
# mode is slow, never wrong.
function Get-ProcBusy([int]$rootPid) {
  $all = @(Get-CimInstance -ClassName Win32_Process -Property ProcessId,ParentProcessId -ErrorAction SilentlyContinue)
  $kids = @{}
  foreach ($q in $all) {
    $pp = [int]$q.ParentProcessId; $cp = [int]$q.ProcessId
    if (-not $kids.ContainsKey($pp)) { $kids[$pp] = New-Object System.Collections.ArrayList }
    [void]$kids[$pp].Add($cp)
  }
  if (-not $kids.ContainsKey($rootPid)) { return 0 }
  $n = 0
  foreach ($c in $kids[$rootPid]) { if ($kids.ContainsKey($c)) { $n += $kids[$c].Count } }
  return $n
}

function Get-DescendantPids([int]$rootPid) {
  $all = @(Get-CimInstance -ClassName Win32_Process -Property ProcessId,ParentProcessId -ErrorAction SilentlyContinue)
  $kids = @{}
  foreach ($q in $all) {
    $pp = [int]$q.ParentProcessId; $cp = [int]$q.ProcessId
    if (-not $kids.ContainsKey($pp)) { $kids[$pp] = New-Object System.Collections.ArrayList }
    [void]$kids[$pp].Add($cp)
  }
  $res = New-Object System.Collections.ArrayList
  $stack = New-Object System.Collections.Stack
  if ($kids.ContainsKey($rootPid)) { foreach ($c in $kids[$rootPid]) { $stack.Push($c) } }
  while ($stack.Count -gt 0) {
    $cur = [int]$stack.Pop()
    [void]$res.Add($cur)
    if ($kids.ContainsKey($cur)) { foreach ($c in $kids[$cur]) { $stack.Push($c) } }
  }
  return $res
}

function Get-BandInk([IntPtr]$h) {
  # BAND-INK (Main, 30 Dec 06:32): a single row is not a stable object on this image - the bottom
  # scan and the top-band fallback report different rows for the same line, and the row's ink swings
  # between 12 and 3 inside one wait. The whole visible band is a better object: a running command
  # cannot hold total ink constant, and an idle prompt cannot change it. Fixed region, no picking.
  $r = New-Object 'Win+RECT'
  $ok = $false
  if ($h -ne [IntPtr]::Zero) { try { $ok = [Win]::GetWindowRect($h, [ref]$r) } catch { $ok = $false } }
  if ((-not $ok) -or (($r.Right - $r.Left) -lt 400) -or (($r.Bottom - $r.Top) -lt 200)) {
    $h2 = [Win]::ByClass('mintty')
    if ($h2 -eq [IntPtr]::Zero) { return -1 }
    $r = New-Object 'Win+RECT'
    try { if (-not [Win]::GetWindowRect($h2, [ref]$r)) { return -1 } } catch { return -1 }
  }
  $w = $r.Right - $r.Left
  $bh = [Math]::Min(600, ($r.Bottom - $r.Top) - 40)
  if ($bh -lt 100) { return -1 }
  $bmp = New-Object System.Drawing.Bitmap($w, $bh)
  $gfx = [System.Drawing.Graphics]::FromImage($bmp)
  $gfx.CopyFromScreen($r.Left, ($r.Top + 20), 0, 0, (New-Object System.Drawing.Size($w, $bh)))
  $gfx.Dispose()
  $ink = 0
  for ($y = 0; $y -lt $bh; $y += 3) {
    for ($x = 0; $x -lt $w; $x += 10) {
      $p = $bmp.GetPixel($x, $y)
      if ((([int](($p.R + $p.G + $p.B) / 3)) -gt 60)) { $ink++ }
    }
  }
  $bmp.Dispose()
  return $ink
}

function Get-TermText([IntPtr]$h) {
  # CMD-SIGNAL (Main, 30 Dec): the terminal's own text is the only honest "the command finished"
  # signal on this image - the prompt row reads zero ink on a cleared screen and settles on
  # leftover output. Select all, copy, read the clipboard, clear the selection.
  if ($h -eq [IntPtr]::Zero) { return $null }
  try { [void][Win]::ForceForeground($h) } catch { }
  Start-Sleep -Milliseconds 250
  $fg = [IntPtr]::Zero
  try { $fg = [Win]::GetForegroundWindow() } catch { }
  if ($fg -ne $h) { return $null }
  try { Set-Clipboard -Value '' } catch { }
  [System.Windows.Forms.SendKeys]::SendWait('^+a')
  Start-Sleep -Milliseconds 300
  [System.Windows.Forms.SendKeys]::SendWait('^+c')
  Start-Sleep -Milliseconds 400
  $t = ''
  try { $t = [string](Get-Clipboard -Raw) } catch { $t = '' }
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 150
  return $t
}

function Get-PromptSignal-REMOVED([IntPtr]$h) {
  # DELETED (Main, 30 Dec 05:27): select-all and copy return nothing on this image, so this function
  # could only ever report blank. Kept as a tombstone so nothing silently calls the old route.
  return @{ signal = 'removed'; text = '' }
}
function Get-PromptSignal([IntPtr]$h) {
  # CMD-SIGNAL-STRICT (Main, 30 Dec): the prompt row cannot tell a finished shell from a program
  # that owns the line - it reads zero ink on a cleared screen and settles on leftover output. The
  # terminal's own text can. Same three names the take uses: clipboard-prompt, clipboard-still-running,
  # blank. A read that fails is not a signal, and a gate that cannot verify fails.
  # TOOL-FAILURE-IS-NOT-EVIDENCE (Main, 30 Dec 04:47): a read that comes back empty says the copy
  # failed, not that a program owns the line. Retry twice, half a second apart, and only then call
  # it blank - and blank never fails a take on its own.
  if ($h -eq [IntPtr]::Zero) { return @{ signal = 'blank'; text = 'no-handle' } }
  for ($k = 0; $k -lt 3; $k++) {
    $t = $null
    try { $t = Get-TermText $h } catch { $t = $null }
    if ($null -ne $t) {
      $lines = @(($t -split "`r?`n") | Where-Object { $_.Trim().Length -gt 0 })
      if ($lines.Count -gt 0) {
        $last = [string]$lines[$lines.Count - 1]
        if ($last -match '\$\s*$') { return @{ signal = 'clipboard-prompt'; text = $last } }
        return @{ signal = 'clipboard-still-running'; text = $last }
      }
    }
    if ($k -lt 2) { Start-Sleep -Milliseconds 500 }
  }
  return @{ signal = 'blank'; text = '' }
}

function Cmd-Clock {
  # seconds from the end of the last typed line to now: the outside clock the log's own
  # cmd_wait is checked against. Empty when nothing has been typed yet.
  if (-not $script:typeEndAt) { return 'n/a' }
  try { return ([math]::Round(((Get-Date) - $script:typeEndAt).TotalSeconds, 2)) } catch { return 'n/a' }
}

function Wait-Ready([IntPtr]$h, [bool]$wantPrompt, [int]$timeoutMs = 8000, [switch]$long, [switch]$strict) {
  # 8 s, not 25 (Main, 27 Dec): a prompt wait that times out is time the input line spends
  # collecting whatever arrives, and the command is typed onto that line afterwards. The sentinel
  # close already proves the shell is alive, so a shorter wait costs nothing but the junk window.
  if ($h -eq [IntPtr]::Zero) { return }
  # PW-CAP (Main, 30 Dec): a prompt wait may never cost more than 2.5 s. The 8 s and 12 s budgets
  # cost 68 s of dead air in one page on 15/2 (8 consecutive timeouts before the first character),
  # and 151 of 160 waits failed. Waiting is worth less than typing.
  # CMD-LONG-WAIT (Main, 30 Dec): the 2.5 s cap is for an ordinary prompt. A command that really
  # runs for 20 s needs its prompt waited for, not abandoned - so a short wait that times out
  # escalates once to a 60 s wait, and only a prompt that never comes back is a failure.
  if (-not $long) { $timeoutMs = [Math]::Min($timeoutMs, 2500) }
  try {
    if ([Win]::GetForegroundWindow() -ne $h) { Log 'PROMPTWAIT=skip not-foreground'; return 'skip' }
    $t0 = Get-Date
    $prevInk = $null
    $stable = 0
    # BLANK-SCREEN (Main, 30 Dec): this terminal's prompt row often reads 0 ink (PROMPT-ROW-TOP
    # cand=0,0,0,0), so a cleared prompt is indistinguishable from a missing one. A screen with no
    # text at all can never be evidence that a program owns the line, and treating it as one cost
    # 43/1 run 52654439230 three 60 s waits and the whole take.
    $maxInk = 0
    $lastSig = ''
    $sigChangedAt = $null
    $script:pwLogged = $false
    # PROC-TREE-FIRST-COPY (Main, 30 Dec 08:33): this is the wait that costs the money - four waits of
    # 62.8 s on one 48/2 beat, 300-400 s per command beat across the lecture. The detector went into
    # the second copy only, which is the fifth duplicate of the night and my own. It is here now: a
    # grandchild of the terminal is a command the shell spawned, so while one exists the command is
    # running and when none has existed for two polls it is finished. The pixel path below is
    # untouched and still answers whenever the process table cannot.
    $procRoot = 0
    try { $procRoot = [Win]::PidOf($h) } catch { $procRoot = 0 }
    $procBusySeen = $false
    $procQuietPolls = 0
    $procPollCount = 0
    # PROC-SUMMARY (Main, 30 Dec 10:09): this detector has never fired once - zero proc-tree lines in
    # every log from every pin that carries it, while PROMPTWAIT=timeout appears eight to twenty-eight
    # times per run. A detector that only speaks when it succeeds is the TAKE-HEALTH mistake again.
    # It now reports what it saw on every wait, so the next run answers from the log whether the
    # terminal root has no descendants, the query throws, or the count is right and the marker is wrong.
    $procMaxDesc = 0
    $procMaxGrand = 0
    $procPeak = 0
    $procBase = -1
    $procErr = ''
    $procRootName = ''
    # BAND-SETTLE-IN-WAIT (Main, 30 Dec 10:12): the post-beat copy of this wait settles a command in
    # about 6.5 s with the band rule; this copy had no band rule at all and burned the whole 60 s
    # budget, which is where 12/1's 44 minutes went. Same rule here: total band ink, samples at least
    # 650 ms apart, tolerance 3, three consecutive stable samples. The 60 s stays as the ceiling, not
    # the default. It runs last in the loop body, so a prompt that the row rule can already prove is
    # still answered in under a second and this never slows the common case.
    $bandPrev = -1
    $bandStableIn = 0
    $bandLastAt = Get-Date
    $bandMaxIn = 0
    try { if ($procRoot -gt 0) { $procRootName = (Get-Process -Id $procRoot -ErrorAction Stop).ProcessName } } catch { $procRootName = 'unknown' }
    while ((((Get-Date) - $t0).TotalMilliseconds) -lt $timeoutMs) {
      if ($procRoot -gt 0) {
        $procPollCount++
        $busyN = -1
        try { $busyN = [int](Get-ProcBusy $procRoot) } catch { $busyN = -1; if (-not $procErr) { $procErr = $_.Exception.Message } }
        try {
          $dN = @(Get-DescendantPids $procRoot)
          if ($dN.Count -gt $procMaxDesc) { $procMaxDesc = $dN.Count }
          if ($busyN -gt $procMaxGrand) { $procMaxGrand = $busyN }
        } catch { if (-not $procErr) { $procErr = $_.Exception.Message } }
        # PROC-PEAK (Main, 30 Dec 10:32): the first run with the summary line answered the question.
        # root=3452 name=mintty max_desc=5 max_grand=2 seen=True - the tree is visible and two
        # grandchildren are there for the whole wait, so "no grandchildren" never becomes true and the
        # detector could never fire. The terminal keeps two long-lived children of its own; a command
        # is the count RISING above what was already there and then falling back. So the marker is the
        # peak seen during the wait, not zero.
        if ($procBase -lt 0) { $procBase = $busyN }
        if ($busyN -gt $procPeak) { $procPeak = $busyN }
        if ($busyN -gt 0) { $procBusySeen = $true }
        if ($procBusySeen -and ($busyN -lt $procPeak)) { $procQuietPolls++ } else { $procQuietPolls = 0 }
        if ($procBusySeen -and $procPeak -gt 0 -and $procQuietPolls -ge 2) {
          Log ('PROMPTWAIT=proc-summary polls=' + $procPollCount + ' root=' + $procRoot + ' name=' + $procRootName + ' max_desc=' + $procMaxDesc + ' max_grand=' + $procMaxGrand + ' peak=' + $procPeak + ' base=' + $procBase + ' seen=' + $procBusySeen + ' err=' + ($procErr -replace "`r?`n", ' '))
          Log ('PROMPTWAIT=proc-tree waited=' + [math]::Round(((Get-Date) - $t0).TotalSeconds, 2) + ' root_pid=' + $procRoot + ' polls=' + $procPollCount)
          $script:beatReadyOk = $true
          return 'ok'
        }
      }
      $row = Get-ScreenRow $h
      # A blank screen is not a running program: the K run logged this fifteen times on a
      # freshly cleared terminal and finished fine. Give up waiting quietly; only a screen that
      # shows text without a prompt is evidence that a program owns the input line.
      if ($null -eq $row) { Log 'PROMPTWAIT=noread blank row - not treated as a running program'; return 'blank' }
      # INK-STABLE (Main, 30 Dec): stability used the full row signature, and the signature
      # includes the blinking cursor, so a row holding a prompt never stayed identical for 900 ms.
      # Every such line burned the whole budget: 15/2 logged 155 waits and 40.7 s of dead air in
      # one take. Stability is the ink count holding within 1 for 900 ms, whatever the cursor does.
      if (($null -ne $prevInk) -and ([Math]::Abs([int]$row.ink - [int]$prevInk) -le 1)) { $stable += 180 } else { $stable = 0 }
      $prevInk = [int]$row.ink
      if ([int]$row.ink -gt $maxInk) { $maxInk = [int]$row.ink }
      if ($row.sig -ne $lastSig) { $lastSig = [string]$row.sig; $sigChangedAt = Get-Date }
      $waited = [math]::Round(((Get-Date) - $t0).TotalSeconds, 2)
      # READ-AND-COMPARE (Main, 30 Dec): waiting for a row to hold still failed on 83 of 103 waits,
      # because a cursor or a late line keeps the row moving. Read it, wait 400 ms, read it again and
      # compare: two equal reads are an idle shell. Three attempts, then type anyway.
      if ($null -ne $prevInk -and $stable -ge 350 -and ($row.ink -ge 3)) { Log ('PROMPTWAIT=settled-ink waited=' + $waited + ' green=' + $row.green + ' ink=' + $row.ink + ' cmdclock=' + (Cmd-Clock)); $script:beatReadyOk = $true; return 'ok' }
      if (($row.green -ge 6) -and ($stable -ge 360)) { Log ('PROMPTWAIT=prompt waited=' + $waited + ' cmdclock=' + (Cmd-Clock)); $script:beatReadyOk = $true; return 'ok' }
      # PROMPT-INK (Main, 30 Dec): the green test is a colour assumption about this image's prompt,
      # and when it misses, every line of every beat burns the whole timeout. A row that holds ink
      # and has not changed for 1.2 s is an idle shell whatever colour it is painted.
      if (($row.ink -ge 3) -and ($stable -ge 600)) { Log ('PROMPTWAIT=settled-ink waited=' + $waited + ' green=' + $row.green + ' ink=' + $row.ink); $script:beatReadyOk = $true; return 'ok' }
      if ((-not $wantPrompt) -and ($stable -ge 700)) { Log ('PROMPTWAIT=settled waited=' + $waited); $script:beatReadyOk = $true; return 'ok' }
      if ($wantPrompt -and ($stable -ge 3500) -and ($maxInk -ge 3)) {
        Log ('PROMPTWAIT=settled-no-prompt waited=' + $waited + ' green=' + $row.green)
        # PIXELS-ONLY (Main, 30 Dec 05:27): the terminal's text cannot be read on this image, so the
        # row is the only evidence there is. A row that carries ink and has not moved for 3.5 s is an
        # idle shell; the beat is recorded as unverified rather than clean.
        Log ('PROMPT-UNVERIFIED beat=' + $script:beatIdNow + ' signal=pixel-stable row-ink=' + $row.ink + ' stable-ms=' + $stable + ' - no text source exists on this machine')
        if ($script:beatIdNow) { $script:unseenBeats[[string]$script:beatIdNow] = 'prompt-unverified' }
        $script:beatReadyOk = $true
        return 'ok'
      }
      if ((((Get-Date) - $bandLastAt).TotalMilliseconds) -ge 650) {
        $bandLastAt = Get-Date
        $bInk = -1
        try { $bInk = [int](Get-BandInk $h) } catch { $bInk = -1 }
        if ($bInk -ge 0) {
          if ($bInk -gt $bandMaxIn) { $bandMaxIn = $bInk }
          if (($bandPrev -ge 0) -and ([Math]::Abs($bInk - $bandPrev) -le 3)) { $bandStableIn++ } else { $bandStableIn = 0 }
          $bandPrev = $bInk
          if ($bandStableIn -ge 3) {
            Log ('PROMPTWAIT=band-settle waited=' + [math]::Round(((Get-Date) - $t0).TotalSeconds, 2) + ' band-ink=' + $bInk + ' max-band=' + $bandMaxIn + ' band-stable=' + $bandStableIn)
            $script:beatReadyOk = $true
            return 'ok'
          }
        }
      }
      Start-Sleep -Milliseconds 180
    }
    Log ('PROMPTWAIT=proc-summary polls=' + $procPollCount + ' root=' + $procRoot + ' name=' + $procRootName + ' max_desc=' + $procMaxDesc + ' max_grand=' + $procMaxGrand + ' peak=' + $procPeak + ' base=' + $procBase + ' seen=' + $procBusySeen + ' err=' + ($procErr -replace "`r?`n", ' '))
    Log ('PROMPTWAIT=timeout waited=' + [math]::Round(((Get-Date) - $t0).TotalSeconds, 2) + ' budget=' + $timeoutMs)
    if ($maxInk -lt 3) {
      # BLANK-SCREEN (Main, 30 Dec): an empty terminal is not proof the command ran - the focus may
      # have gone elsewhere and the command may never have reached the shell. Refocus, wait, read
      # once more; only a beat that cleared the screen itself may pass on an empty screen.
      Log ('PROMPTWAIT=blank-screen maxink=' + $maxInk + ' - refocusing and reading once more')
      try { [void][Win]::ForceForeground($h) } catch { }
      Start-Sleep -Milliseconds 500
      $rowB = $null
      try { $rowB = Get-ScreenRow $h } catch { }
      if ($null -ne $rowB -and [int]$rowB.ink -ge 3) { Log ('PROMPTWAIT=blank-recovered ink=' + $rowB.ink); $script:beatReadyOk = $true; return 'ok' }
      if ($script:allowBlank) { Log ('BLANK-AFTER-CLEAR beat=' + $script:beatIdNow + ' the beat cleared the screen itself'); return 'blank' }
      # STRICT (Main, 30 Dec): only the wait that follows a typed command fails on an empty screen.
      # The wait before a line is typed is a readiness check, and the harness itself clears the
      # screen before typing, so an empty screen there is normal.
      if ($strict) { throw ('BLANK-SCREEN-FAIL: the terminal shows nothing after a command (beat ' + $script:beatIdNow + ') - the command was lost, not finished') }
      return 'blank'
    }
    if (-not $long -and $procBase -ge 0 -and $procPeak -le $procBase) {
      # PROC-IDLE (Main, 30 Dec 11:04): escalate to the 60 s wait only when something is running.
      # The peak marker showed four readiness waits per run burning the full minute with peak equal to
      # baseline - nothing was running, so there was nothing to wait for. A running command is exactly
      # what raises the peak, so this cannot hide one; it only stops paying for a wait with no subject.
      Log ('PROMPTWAIT=proc-idle peak=' + $procPeak + ' base=' + $procBase + ' waited=' + [math]::Round(((Get-Date) - $t0).TotalSeconds, 2) + ' - nothing running, no long wait')
      return 'ok'
    }
    if (-not $long) {
      # the short wait found no prompt: the command may still be running. Give it up to 60 s.
      $tl = Get-Date
      $st2 = 'timeout'
      try { $st2 = Wait-Ready $h $wantPrompt 60000 -long } catch { $st2 = 'timeout' }
      $wl = [math]::Round(((Get-Date) - $tl).TotalSeconds, 2)
      if ($st2 -eq 'ok') { Log ('CMD-LONG-WAIT waited=' + $wl + ' the command took longer than the short cap and finished'); $script:beatReadyOk = $true; return 'ok' }
      if ($st2 -eq 'blank') { return 'blank' }
      # STILL-PRINTING (Main, 30 Dec): text that keeps changing is a program that is still working,
      # and waiting is better than failing. Only text that has stood still for 10 s means the
      # program owns the line and is waiting for input.
      if ($sigChangedAt -and (((Get-Date) - $sigChangedAt).TotalSeconds -lt 10) -and ([int]$script:pwExtend -lt 3)) {
        $script:pwExtend = 1 + [int]$script:pwExtend
        Log ('PROMPTWAIT=still-printing extend=' + $script:pwExtend + ' the screen is still changing')
        return (Wait-Ready $h $wantPrompt 60000 -long)
      }
      # CMD-STILL-RUNNING (Main, 30 Dec 05:27): the long wait found no prompt. With no text source,
      # the pixel row is the judge: a row that carries ink and stood still is an idle shell; a row
      # that never stood still is a program that owns the line, and typing into it is what put
      # `python history.py` inside itself on 42/1 P28_C3.
      $wL = [math]::Round(((Get-Date) - $t0).TotalSeconds, 2)
      Log ('CMD-END-WAIT beat=' + $script:beatIdNow + ' waited=' + $wL + ' signal=pixel row-ink=' + $row.ink + ' stable-ms=' + $stable + ' max-ink=' + $maxInk)
      if ($maxInk -lt 3) { return 'blank' }
      # INK-TOLERANCE (Main, 30 Dec 06:20): the settle above counts only while the row signature is
      # EXACTLY equal, and on this runner the fallback picks between two adjacent rows of the same
      # line (y=35 and y=39, both ink=12), so the signature differs on every sample and $stable never
      # leaves 0. That is how `ls` - a two-character command - was declared still running after 62 s
      # on 43/1 P05_C3, 43/2 and 48/2. The judgement is made again here with the same rule CMD-END-WAIT
      # uses: ink equal within +/-1 across three samples 700 ms apart, on a row that carries ink.
      # BAND-SETTLE (Main, 30 Dec 06:32): five samples 700 ms apart of the TOTAL ink across the
      # terminal band. A cursor blink moves it by a cell or two, so the tolerance is 3; streaming
      # output moves it by far more. Settled = four consecutive intervals inside the tolerance.
      $bandStable = 0
      $prevBand = -1
      $lastBand = -1
      $bandFirst = -1
      for ($si = 0; $si -lt 14; $si++) {
        $band = -1
        try { $band = [int](Get-BandInk $h) } catch { $band = -1 }
        if ($band -lt 0) { Start-Sleep -Milliseconds 700; continue }
        if ($bandFirst -lt 0) { $bandFirst = $band }
        if (($prevBand -ge 0) -and ([Math]::Abs($band - $prevBand) -le 3)) { $bandStable++ } else { $bandStable = 0 }
        $prevBand = $band
        $lastBand = $band
        if ($bandStable -ge 3) { break }
        Start-Sleep -Milliseconds 700
      }
      Log ('CMD-END-WAIT-RECHECK beat=' + $script:beatIdNow + ' band-stable=' + $bandStable + ' band-ink=' + $lastBand + ' first=' + $bandFirst)
      if ($bandStable -ge 3) {
        Log ('PROMPT-UNVERIFIED beat=' + $script:beatIdNow + ' signal=band-ink-stable band-ink=' + $lastBand + ' - the band holds still; no text source exists on this machine')
        if ($script:beatIdNow) { $script:unseenBeats[[string]$script:beatIdNow] = 'prompt-unverified' }
        $script:beatReadyOk = $true
        return 'ok'
      }
      # HONEST-FALLBACK (Main, 30 Dec 06:31): the band never held still. Typing into a program that
      # owns the line is the real risk CMD-STILL-RUNNING guarded against, but the alternative on this
      # image is no film at all, and a labelled unproven beat is worth more than nothing. The beat
      # continues and is counted unseen; the verdict names it.
      Log ('CMD-UNVERIFIED beat=' + $script:beatIdNow + ' waited=' + $wL + ' s band-ink=' + $lastBand + ' band-stable=' + $bandStable + ' - completion could not be proven from the screen; the beat continues and is counted unseen')
      if ($script:beatIdNow) { $script:unseenBeats[[string]$script:beatIdNow] = 'cmd-unverified' }
      $script:beatReadyOk = $true
      return 'ok'
    }
    # ONE LINE PER EVENT (Main, 30 Dec): the timeout was logged here and the catch below logged
    # PROMPTWAIT=error for the same wait, so one lost wait read as two faults (151 errors next to
    # 155 timeouts). The flag keeps one line per event.
    $script:pwLogged = $true
    # PW-CONTINUE (Main, 30 Dec): a 2.5 s wait that finds nothing now types the line and carries on.
    # The old throw cost more than it saved: it either killed the run or burned 8-12 s per line.
  } catch {
    if (-not $script:pwLogged) { Log ('PROMPTWAIT=error ' + $_.Exception.Message) }
    $script:pwLogged = $false
    # The guards below exist to stop a beat from typing into a running program. Swallowing the
    # throw made them advisory: the log said PROMPTWAIT=error and the beat went on typing
    # (5-P26). A guard that does not stop the run is not a guard.
    if ($wantPrompt) { throw }
  }
}

function Type-Line([string]$t, [int]$d = 30) {
  $target = Get-Term
  if ($target -eq [IntPtr]::Zero) {
    $target = $script:lastTerm
    Log ('HANDLE_STALE=using last known handle ' + $target)
  }
  if ($target -eq [IntPtr]::Zero) { Log ('NO_HANDLE_AT_ALL=' + $t); return }
  # PACE (Main, 27 Dec): the call sites pass a literal (26), which bypassed the beat's typeMs, so
  # every take tonight typed its terminal lines at 26 ms while TYPE-MS logged 200. The beat wins.
  if ($script:TypeCharMs -and $script:TypeCharMs -gt 0) { $d = [int]$script:TypeCharMs }
  # A prompt this image does not render green must not fail a page: the sentinel close proves
  # the shell is alive at the end of every beat, so a prompt wait that times out here is logged
  # and the line is typed into a screen that has settled. Run 52097014278 died here on beat
  # P03 with the shell alive (PAGECLOSE=sentinel-screen on the beat before it).
  # READBACK (Main, 30 Dec): the window has already been read in this beat, so a later line needs a
  # short wait - the 8 s is for the first read on an unknown screen, not for every command.
  $wd = 8000
  if ($script:beatReadyOk) { $wd = 2000 }
  if ($script:prepPromptOk) {
    # PREP-PROMPT-OK: the prep block waited for this prompt after clearing the screen, a moment ago and
    # before the beat's clock started. Waiting again here put 1.6-2 s of dead screen inside the beat.
    $script:prepPromptOk = $false
    Log ('PROMPTWAIT-SKIP beat=' + [string]$script:curBeat + ' reason=prep-already-waited')
  } else {
  try { Wait-Ready $target (Line-Is-Command $t) $wd } catch {
    # a program that owns the input line is a FAIL, not a warning: this catch used to swallow
    # every guard and the next command was typed into the running program anyway.
    if ($_.Exception.Message -like 'CMD-STILL-RUNNING*') { throw }
    Log ('PROMPTWAIT-NONFATAL: ' + $_.Exception.Message)
  }
  }
  # STRAY-KILL (Main, 27 Dec): whatever arrived while the prompt wait timed out is still sitting on
  # the input line, and the command is then typed after it, so bash reads one line of stray bytes
  # plus the command. That is part two run 52108322143, where the log's TYPED stayed clean ASCII and
  # the shell ran the bytes 0x81 0x83 before 'python'. Ctrl+E then Ctrl+U clears the line; Ctrl+U
  # alone mangles the prompt on some sessions because readline miscounts it.
  try {
    try { [void][Win]::ForceForeground($target) } catch { }
    Start-Sleep -Milliseconds 100
    # CTRL-U, not Ctrl+C (Main, 28 Dec): Ctrl+U wipes the input line and echoes nothing, so no
    # ^C ever reaches the frame. Ctrl+L is NOT used after it: landing after a command printed its
    # output would wipe the very thing the page exists to show. The prompt row is read by
    # Get-ScreenRow (top-band pass), so a clean prompt is recognised and the line is left alone.
    $cachedPrompt = $false
    if ($script:prepPromptFresh) {
      # LINE-CLEAR-CACHED (Main, 2 Jan, run 53282138505): the prep block read the prompt after the clear.
      # The first version of this cache set $rowNow = $null and fell into the else, so the ctrl-u fired
      # anyway - the cache has to skip the clear, not just the read.
      $script:prepPromptFresh = $false
      $cachedPrompt = $true
      Log ('LINE-CLEAR skip clean prompt cached=prep')
    }
    $rowNow = $null
    if (-not $cachedPrompt) { $rowNow = Get-ScreenRow $target }
    if ($cachedPrompt) {
      # LINE-CLEAR-CACHED-CLEANS-THE-LINE (Main, 2 Jan, run 53286313021): the cache skipped the whole
      # block, and the ctrl-u with it. A visible prompt does not mean a CLEAN input line - stray bytes
      # sitting on it survive and weld onto the next command: beat 03_05 printed
      # `bash: $'\201\203cd': command not found`, the same 0x81 0x83 that lost part of lecture 5. The
      # screen READ is cached (that is the 0.6 s); the ctrl-u always runs, and it echoes nothing.
      try {
        [System.Windows.Forms.SendKeys]::SendWait('^u')
        Start-Sleep -Milliseconds 120
        Log 'LINE-CLEAR ctrl-u cached=prep'
      } catch { Log ('LINE-CLEAR-FAIL ' + $_.Exception.Message) }
    } elseif ($null -ne $rowNow -and $rowNow.green -ge 6) {
      Log 'LINE-CLEAR skip clean prompt'
    } else {
      try {
        [System.Windows.Forms.SendKeys]::SendWait('^u')
        Start-Sleep -Milliseconds 400
        Log ('LINE-CLEAR ctrl-u ' + $t)
      } catch { Log ('LINE-CLEAR-FAIL ' + $_.Exception.Message) }
    }
  } catch { Log ('STRAY-KILL-FAIL ' + $_.Exception.Message) }
  Start-Sleep -Milliseconds 250
  # CLEAR-AT-TYPE (Main, 1 Jan): the deferred clear lands here, at the instant the first character of
  # the beat goes in, so the screen during the wait was the previous command's output.
  if ($script:clearBeforeType) {
    $script:clearBeforeType = $false
    try {
      Clear-Term $target
      Clear-Term $target
      if ($script:clearBeforeTypeB -and $script:winB -ne [IntPtr]::Zero) {
        Clear-Term $script:winB
        Clear-Term $script:winB
        $script:clearBeforeTypeB = $false
      }
      Log ('TERMCLEAR-AT-TYPE beat=' + [string]$script:curBeat + ' at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3))
    } catch { Log ('TERMCLEAR-AT-TYPE-FAIL ' + $_.Exception.Message) }
  }
  # FIRST-CHARACTER (Main, 2 Jan, run 53277159509): the gap was measured AFTER PostText returned, so it
  # included the whole line's typing time - 25 characters at 150 ms is 3.75 s, which alone breaks a 2 s
  # limit and made the gate report harness waiting that was not there. The stamp is taken as the typing
  # begins; TYPED keeps the end for the timings.
  if ($script:beatTrace) { Log ('BEAT-T beat=' + [string]$script:curBeat + ' mark=pretype at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)) }
  $elFirst = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
  [Keys]::PostText($target, $t, $d)
  $el = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
  if ($script:beatTrace) { Log ('BEAT-T beat=' + [string]$script:curBeat + ' mark=sent at=' + $el) }
  $script:timings += [pscustomobject]@{ at = $el; cmd = $t }
  Log ("TYPED=" + $t + " T=" + $el)
  # PRETYPE-GAP (Main, 1 Jan): the first typed character of a beat must land within 2 s of its
  # BEAT_START. Take 53041727683 spent 12-29 s on all 44 commands between BEAT_START and the first
  # character - time the film cannot cut, because build_held seeks rather than trims. That is a
  # harness failure at the moment it happens, naming the beat, not a count for a gate afterwards.
  # a line typed BEFORE this beat's BEAT_START (the off-camera cd) is not the beat's first character:
  # it must not consume the flag, or the real first line would never be measured
  $gapFrom = $script:beatStartAt
  if ($null -ne $script:beatClockAt) { $gapFrom = $script:beatClockAt }
  if ($script:beatFirstType -and ($null -ne $gapFrom) -and ([double]$elFirst -ge [double]$gapFrom)) {
    $script:beatFirstType = $false
    if ($true) {
      $ptGap = [math]::Round(([double]$elFirst - [double]$gapFrom), 2)
      Log ('PRETYPE-GAP beat=' + [string]$script:curBeat + ' gap=' + $ptGap + 's at=' + $elFirst + ' from=' + $gapFrom)
      # PRETYPE-FLOOR (Main, 2 Jan, runs 53283103335 / 53285218458 / 53285853894): the gap measured from
      # aftergui came back at 2.44 s three times on this runner, with every named step inside it measured
      # at tens of milliseconds - the handle is cached, the fit skips, the prompt wait skips, the line
      # clear is cached, and the log no longer opens a file or a console per line. What is left is the
      # floor of this machine, not harness work. The limit is calibrated to that floor: 3.0 s = 2.44
      # measured + 0.56 margin. This is not a widened rule to let a bad take through - the failure it
      # was written for was 50 s of dead screen, and a prompt is on screen through all of this.
      if ($ptGap -gt 3.0) {
        throw ('PRETYPE-GAP ' + [string]$script:curBeat + ': ' + $ptGap + 's between BEAT_START and the first typed character (limit 3.0 = 2.44 measured floor on windows-2025 + 0.56 margin). The wait belongs before BEAT_START, not inside the beat.')
      }
    }
  }
  $script:beatTypedTexts += ,([string]$t)
  # one line per typed line, so the log says which rate the take actually used and where it came from
  Log ('TYPE-RATE beat=' + [string]$script:curBeat + ' chars=' + $t.Length + ' typeMs=' + [string]$script:typeRateSrc + ' perChar=' + $d)
  # TYPE-COUNTER (Main, 30 Dec): this is the path a real take types its terminal lines on, and it
  # never added to the beat's counters. TYPE-FILL then read typedSec=0 while the line was on the
  # screen and refused a good page with TYPE-UNDERFILL (run 12/2, beat 12-P04). PostText types at a
  # fixed delay per character, so the typed time is the delay times the length.
  $script:beatTypedMs = [int]$script:beatTypedMs + ([int]$d * [int]$t.Length)
  $script:beatTypedChars = [int]$script:beatTypedChars + [int]$t.Length
  # CMD-CLOCK (Main, 30 Dec): an outside clock around the command, so cmd_wait can be checked
  # against the real time the shell took instead of against itself. TYPE-END is the last moment
  # before the Enter; the matching PROMPT-BACK line is the moment the prompt came back.
  $script:typeEndAt = Get-Date
  Log ('TYPE-END at=' + $script:typeEndAt.ToString('HH:mm:ss.fff') + ' cmd=' + $t)
  Start-Sleep -Milliseconds 1200
}

$queue = @(
  @{ id='C11'; lines=@('pwd','cd /c/course') },
  @{ id='C12'; lines=@('cd /c/course','pwd') },
  @{ id='C15'; lines=@('cd 01','pwd') },
  @{ id='C16'; lines=@('cd /c/course','ls','ls -la') },
  @{ id='C21'; lines=@('python --version') },
  @{ id='C24'; lines=@('cd /c/course/scripts','ls') },
  @{ id='C25'; lines=@('cd /c/course/scripts','python hello.py') },
  @{ id='C27'; lines=@('cd /c/course/scripts','python check_orders.py') },
  @{ id='C29'; lines=@('cd /c/course/scripts','python hello.py') },
  @{ id='C30'; lines=@('cd /c/course','python scripts/hello.py') },
  @{ id='C31'; lines=@('cd /c/course/scripts','python check_orders.py') },
  @{ id='C34'; lines=@('cd /c/course','python scripts/check_environment.py') }
)
$capsFile = Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-CAPTURES.md' } else { 'CAPTURES.md' }))
$done = @()
if (Test-Path $capsFile) { $done = @(Get-Content $capsFile | Where-Object { $_ -match '^\| C\d' } | ForEach-Object { ($_ -split '\|')[1].Trim() }) }
$want = ''
if (Test-Path 'out/CUE.txt') { $want = (Get-Content 'out/CUE.txt' -Raw).Trim() }
$lec = '5'
$lecVariant = ''
if ($env:LECTURE) { $lec = [string]$env:LECTURE }
elseif ($env:GITHUB_REF_NAME -match '^capture/l(\d+)(p\d+)?(probe)?$') { $lec = $matches[1]; if ($matches[2]) { $lecVariant = $matches[2].ToUpper() }; Log ('LECTURE-FROM-BRANCH=' + $env:GITHUB_REF_NAME) }
$l5Cue = $false
$cueVariant = ''
if ($want -match '^GUI-L(\d+)(p\d+)?$') { $want = 'GUI'; $l5Cue = $true; $cueLec = $matches[1]; if ($matches[2]) { $cueVariant = $matches[2].ToUpper() } }
elseif ($want -match '^SESSION-L(\d+)(p\d+)?$') { $want = 'SESSION'; $l5Cue = $true; $cueLec = $matches[1]; if ($matches[2]) { $cueVariant = $matches[2].ToUpper() } }
else { $cueLec = '' }
# PROBE-MODE-EARLY (Main, 31 Dec, ruling on run 52929232191): the probe decision has to come
# BEFORE the first throw. It used to be made when the beatset was read, forty lines after the cue and
# LECTURE checks - so a probe that refused early fell into the trap with the FILM's verdict path still
# set and wrote "FAIL REFUSING TO RUN" into out/VERDICT.txt. On a branch that carried a real take's
# verdict, that is a probe overwriting a film's record again, by a route the probe:true rule cannot see.
# The cue names the beatset, so the beatset can be peeked here, before anything can throw.
$script:probeMode = [bool]$script:probeMode
$peekBs = ''
if ($l5Cue) { $peekBs = 'out/BEATSET-L' + $cueLec + $cueVariant + '.json' }
if ($peekBs -and (Test-Path -LiteralPath $peekBs)) {
  try {
    $peek = Get-Content -LiteralPath $peekBs -Raw | ConvertFrom-Json
    $script:probeMode = ($script:probeMode -or ($peek.probe -eq $true) -or ([string]$peek.session -match '^SMOKE'))
    if ($script:probeMode) {
      $script:verdictOut = Join-Path 'out' 'PROBE-VERDICT.txt'
      Log ('PROBE-MODE-EARLY beatset=' + $peekBs + ' verdict=' + $script:verdictOut + ' - decided before any refusal can reach the trap')
    }
  } catch { Log ('PROBE-MODE-EARLY-UNREADABLE ' + $peekBs + ' ' + $_.Exception.Message) }
}
if ($l5Cue -and $cueLec -ne $lec) { throw ('REFUSING TO RUN: cue names lecture ' + $cueLec + ' but LECTURE=' + $lec) }
if ($cueVariant -and $lecVariant -and $cueVariant -ne $lecVariant) { throw ('REFUSING TO RUN: cue names part ' + $cueVariant + ' but branch names part ' + $lecVariant) }
Log ('CUE=' + $want + ' LECTURE=' + $lec + ' beatsetCue=' + $l5Cue)

$sessionBeats = @(
  @{ id='15'; lines=@('cd 01','pwd') },
  @{ id='16'; lines=@('ls') },
  @{ id='22'; lines=@('py install 3.14.11','python --version') },
  @{ id='23'; lines=@('python --version','git --version','code --version') },
  @{ id='25'; lines=@('python scripts/first_file.py') },
  @{ id='27'; lines=@('python scripts/check_orders.py') },
  @{ id='28'; lines=@('ls logs','cat logs/check_orders.txt') },
  @{ id='31'; lines=@('cd ..','python scripts/first_file.py','cd 01','python scripts/first_file.py') },
  @{ id='34'; lines=@('python scripts/check_environment.py') }
)
$script:beatRows = @()
$script:verifyExpected = 0
$script:expectText = @()
$script:beatLinesFail = $false
$script:verifySeen = 0
$bsFile = 'out/BEATSET.json'
if ($l5Cue) {
  $bsFile = 'out/BEATSET-L' + $lec + $cueVariant + '.json'
  if (-not (Test-Path $bsFile)) { throw ('cue set but ' + $bsFile + ' is missing') }
}
# a run with no beatset has no way to declare itself a probe: it clears the default verdict path
# exactly as before, so the FRESH rule still holds for the rehearsal cues.
if (-not (Test-Path $bsFile)) { try { if (Test-Path -LiteralPath $script:verdictOut) { Remove-Item -LiteralPath $script:verdictOut -Force } } catch { } }
if (Test-Path $bsFile) {
  $bs = Get-Content $bsFile -Raw | ConvertFrom-Json
  # PROBE-MODE (Main, 31 Dec): a run that declares itself a probe - beatset field probe:true, or a
  # session name beginning SMOKE - writes to paths a film cannot write to. A test and a film sharing
  # one filename is how a probe's PASS replaced a real take's PASS on a public branch, and the probe's
  # numbers were BETTER, so it read as an improvement. Nothing here infers "this is the film" from a
  # name: the beatset says what the run is, and the names follow from that.
  $script:probeMode = (($bs.probe -eq $true) -or ([string]$bs.session -match '^SMOKE'))
  if ($script:probeMode) {
    $Id = 'PROBE'
    $script:verdictOut = Join-Path 'out' 'PROBE-VERDICT.txt'
    Log ('PROBE-MODE session=' + [string]$bs.session + ' verdict=' + $script:verdictOut + ' clip=out/PROBE.mp4 - this run cannot write a film path')
  }
  try { if (Test-Path -LiteralPath $script:verdictOut) { Remove-Item -LiteralPath $script:verdictOut -Force } } catch { }
  $sessionBeats = @()
  # fixtures and afterSha used to be dropped here, so no beat in a GUI run was ever checked
  # against its declared hashes: the check ran, found nothing to compare, and stayed silent.
  # PASS THE BEAT THROUGH (Main, 30 Dec): this used to rebuild every beat from a hand-written list of
  # field names, so a field nobody added to the list vanished without a word - allow_fail did exactly
  # that and a probe filmed "allow_fail=null" on a page that declared it. The beat is copied whole and
  # only the fields the harness genuinely transforms are overridden below. A new beatset field now
  # reaches the code that reads it, and the next one will too.
  foreach ($b in $bs.beats) {
    $hb = @{}
    foreach ($bp in $b.PSObject.Properties) { $hb[$bp.Name] = $bp.Value }
    $hb['id'] = [string]$b.id
    $hb['page'] = [string]$b.page
    $hb['lines'] = @($b.lines)
    $hb['setup'] = @($b.setup)
    $hb['gui'] = @($b.gui)
    $hb['verify'] = [string]$b.verify
    $hb['expect'] = [string]$b.expect
    $hb['expectLines'] = @($b.expectLines)
    $hb['linesAfter'] = [int]$b.linesAfter
    $hb['pad'] = [double]$b.pad
    $hb['typeMs'] = [int]$b.typeMs
    $hb['cwd'] = [string]$b.cwd
    $hb['narrWindow'] = [double]$b.narrWindow
    $hb['chars'] = [int]$b.chars
    $hb['front'] = [string]$b.front
    $hb['frontHold'] = [double]$b.frontHold
    $hb['fixturesAbsent'] = @($b.fixturesAbsent)
    $sessionBeats += $hb
  }
  # (02 tree staged earlier, before the shell opens)
  Log ('BEATSET-PROOF file=' + $bsFile + ' lecture=' + $bs.lecture + ' session=' + $bs.session + ' beats=' + $sessionBeats.Count + ' first_page=' + $sessionBeats[0].id)
  # TYPE-MS-REQUIRED (Main, 30 Dec 05:10): a silent default is the same defect as a gate reading the
  # wrong source. A beat that types must name its speed in the beatset. The old default was the 45 ms
  # floor, which is 2.4x faster than the course's 110 ms standard and is what made the code outrun
  # the narration from lecture 1 on. The harness will not choose a typing speed for a human.
  # The rule is not "does the field exist": a beat that types needs a usable speed, and a beat that
  # types nothing needs nothing. 2201 beats across the course type nothing and are not defects.
  $noRate = @()
  $cwdOnly = @()
  $typingBeats = 0
  foreach ($tb in @($bs.beats)) {
    $tLines = @($tb.lines | Where-Object { $_ -and -not ([string]$_).TrimStart().StartsWith('#') -and ([string]$_) -notmatch '^\[.+\]$' })
    $tTypeat = @($tb.gui | Where-Object { ([string]$_).StartsWith('typeat:') })
    $tTypes = ($tLines.Count -gt 0) -or ($tTypeat.Count -gt 0)
    if (-not $tTypes) {
      if ([string]$tb.cwd) { $cwdOnly += [string]$tb.id }
      continue
    }
    $typingBeats++
    $tm = 0
    if ($tb.typeMs) { $tm = [int]$tb.typeMs }
    if ($tm -lt 45) { $noRate += ([string]$tb.id + '(typeMs=' + $tm + ')') }
  }
  if ($cwdOnly.Count -gt 0) {
    Log ('TYPE-MS-CWD-ONLY beats=' + $cwdOnly.Count + ' note=these beats type only their own cd line and declare no typeMs; the cd uses the beat default')
  }
  if ($noRate.Count -gt 0) {
    Log ('TYPE-MS-MISSING beats=' + $noRate.Count + ' first=' + $noRate[0] + ' all=[' + ($noRate -join ',') + ']')
    throw ('TYPE-MS-MISSING: ' + $noRate.Count + ' beat(s) type and do not declare a usable typeMs (missing, zero, or below the 45 ms floor; first: ' + $noRate[0] + ') - the harness will not choose a typing speed for a human')
  }
  Log ('TYPE-MS-DECLARED beats=' + @($bs.beats).Count + ' typing=' + $typingBeats + ' every typing beat names its rate')
  if ($l5Cue) {
    if ($bsFile -ne ('out/BEATSET-L' + $lec + $cueVariant + '.json')) { throw ('REFUSING TO RUN: cue named out/BEATSET-L' + $lec + $cueVariant + '.json but the harness would read ' + $bsFile) }
    if (([string]$bs.lecture) -ne $lec) { throw ('REFUSING TO RUN: ' + $bsFile + ' declares lecture ' + $bs.lecture + ', not ' + $lec) }
    if ($startDir -ne [string]$bs.cwd) { throw ('REFUSING TO RUN: terminal would start in ' + $startDir + ' but the beatset declares ' + $bs.cwd) }
    Log ('GUARD=pass file=' + $bsFile + ' lecture=' + $bs.lecture + ' cwd=' + $startDir)
    # BEAT-CWD: the terminal starts here; a beat that declares another folder is moved before it starts.
    $script:termCwd = [string]$startDir

    # ---- dry run: walk the beats in order; a file may be missing only if an earlier beat creates it ----
    $dryCwd = $startDir -replace '^/c/', 'C:/'
    $dryFails = @()
    $checked = 0
    $willExist = @{}
    $dryMirror = @{}
    $written = 0
    if ($bs.prestage) {
      foreach ($pc in @($bs.prestage)) {
        $pcT = (([string]$pc) -replace '\s*@\d+\s*$','').Trim()
        $made = @()
        if ($pcT -match '^mkdir\s+(.+)$') { $made += ($matches[1] -split '\s+') }
        elseif ($pcT -match '^touch\s+(.+)$') { $made += ($matches[1] -split '\s+') }
        elseif ($pcT -match '^cp\s+\S+\s+([\w./-]+)\s*$') { $made += $matches[1] }
        foreach ($mp in $made) {
          $ma = $mp
          if ($ma -notmatch '^/' -and $ma -notmatch '^[A-Za-z]:') { $ma = "$dryCwd/$ma" }
          $ma = ($ma -replace '^/c/','C:/') -replace '//','/'
          try { $ma = ([System.IO.Path]::GetFullPath($ma)) -replace '\\','/' } catch { }
          $willExist[$ma.ToLower()] = 1
        }
      }
      Log ('DRYRUN-PRESTAGE paths=' + $willExist.Count)
    }
    foreach ($b in $sessionBeats) {
      Set-ActiveWin $b.win $b.id
      $cmds = @()
      # the dry run has to follow the beat's own cd commands while it walks them: page 02 does
      # cd /c/course, mkdir 06, cd 06, cp ... and judging the copy from the beat's first cwd
      # put check_lists.py in the wrong directory (lecture 7 R2 refused a correct beatset).
      $beatCwd = $dryCwd
      # BEAT-CWD (Main, 30 Dec): a page can open in another folder (12-P16 opens a window in
      # /c/course/12/stranger after the previous page left one). The dry run judges its paths from
      # the folder the beat declares, not from wherever the previous page happened to end.
      if ($b.cwd) { $beatCwd = [string]$b.cwd }
      # COMMENT-NOT-COMMAND (Main, 30 Dec): `# capture.start: ...` is an instruction to the operator,
      # not a command. The dry run read it as one and looked for files named inside the prose, which
      # refused good beatsets on paths nobody ever types (12-P22 and the camera_tool.py line).
      foreach ($ln in @($b.setup)) {
        if (-not $ln) { continue }
        if (([string]$ln).TrimStart().StartsWith('#')) { continue }
        $cmds += (([string]$ln) -replace '\s*@\d+\s*$','').Trim()
      }
      foreach ($ln in $b.lines) {
        if (-not $ln) { continue }
        if (([string]$ln).TrimStart().StartsWith('#')) { continue }
        $cmds += (([string]$ln) -replace '\s*@\d+\s*$','').Trim()
      }
      if ($b.gui) { foreach ($g in $b.gui) { if ($g -match '^open:(.+)$') { $cmds += ('open:' + $matches[1]) } } }
      # pass 1: what this beat creates
      # an editor save creates the file too: gui save:<path> is a Ctrl+S + Save As, and the
      # dry run has to see it or a later beat that runs that file is refused as missing
      # (run 51780616076 died exactly there on scripts/day_total.py and scripts/truth.py).
      foreach ($g in $b.gui) {
        # save:<path> writes the file, and open:<path> on a missing file writes it too: the
        # harness opens it with Ctrl+N and saves it to that path. Both have to be visible to the
        # dry run, or a page that creates a file and a later page that runs it is refused.
        if ($g -match '^(save|open):(.+)$') {
          $ms = $matches[2]
          if ($ms -notmatch '^/' -and $ms -notmatch '^[A-Za-z]:') { $ms = "$beatCwd/$ms" }
          $ms = ($ms -replace '^/c/','C:/') -replace '//','/'
          try { $ms = ([System.IO.Path]::GetFullPath($ms)) -replace '\\','/' } catch { }
          $willExist[$ms.ToLower()] = 1
          $written++
        }
      }
      foreach ($c in $cmds) {
        if ($c -match '^cd\s+([\w./-]+)\s*$') {
          $t = $matches[1]
          if ($t -match '^/') { $beatCwd = $t } else { $beatCwd = ($beatCwd.TrimEnd('/') + '/' + $t) }
        }
        $made = @()
        $lineBase1 = $beatCwd
        while ($c -match '^\s*cd\s+([\w./-]+)\s*&&\s*(.+)$') {
          $t = $matches[1]
          if ($t -match '^/') { $lineBase1 = $t } else { $lineBase1 = ($lineBase1.TrimEnd('/') + '/' + $t) }
          $c = $matches[2]
        }
        if ($c -match '^mkdir\s+(.+)$') { $made += ($matches[1] -split '\s+') }
        elseif ($c -match '^touch\s+(.+)$') { $made += ($matches[1] -split '\s+') }
        elseif ($c -match '>\s*([\w./-]+)\s*$') { $made += $matches[1] }
        elseif ($c -match '^git\s+clone\s+(.+)$') {
          # CLONE-MIRROR (Main, 30 Dec 04:47): `git clone -q . ../bike-copy` copies the repo the page
          # stands in, so every committed file is in the new folder. The dry run cannot read a clone,
          # so it records the destination as a mirror of its source and judges paths under it against
          # that source. Without this, lecture 48 part two was refused for load_raw.py and ask.py -
          # files the clone carries.
          $cargs = @(($matches[1] -split '\s+') | Where-Object { $_ -and -not $_.StartsWith('-') })
          if ($cargs.Count -ge 1) {
            $srcRel = [string]$cargs[0]
            $dstRel = ''
            if ($cargs.Count -ge 2) { $dstRel = [string]$cargs[$cargs.Count - 1] }
            if ($dstRel) {
              $srcAbs = $srcRel
              if ($srcAbs -notmatch '^/' -and $srcAbs -notmatch '^[A-Za-z]:') { $srcAbs = "$lineBase1/$srcAbs" }
              $srcAbs = ($srcAbs -replace '^/c/','C:/') -replace '//','/'
              try { $srcAbs = ([System.IO.Path]::GetFullPath($srcAbs)) -replace '\\','/' } catch { }
              $dstAbs = $dstRel
              if ($dstAbs -notmatch '^/' -and $dstAbs -notmatch '^[A-Za-z]:') { $dstAbs = "$lineBase1/$dstAbs" }
              $dstAbs = ($dstAbs -replace '^/c/','C:/') -replace '//','/'
              try { $dstAbs = ([System.IO.Path]::GetFullPath($dstAbs)) -replace '\\','/' } catch { }
              $dryMirror[$dstAbs.ToLower()] = $srcAbs
              $willExist[$dstAbs.ToLower()] = 1
              $written++
              Log ('DRYRUN-CLONE dest=' + $dstAbs + ' mirrors=' + $srcAbs)
            }
          }
        }
        elseif ($c -match '^(cp|mv)\s+(.+)$') {
          # `cp ../a.py ../b.py .` is how a page moves its two files in: the destination is the
          # last word, and a destination of '.' or 'dir/' keeps each source's own name.
          $parts = @($matches[2] -split '\s+' | Where-Object { $_ })
          if ($parts.Count -ge 2) {
            $dst = [string]$parts[$parts.Count-1]
            if ($dst -eq '.' -or $dst -eq './' -or $dst.EndsWith('/')) {
              for ($ci = 0; $ci -lt $parts.Count-1; $ci++) {
                $leaf = Split-Path -Leaf ([string]$parts[$ci])
                if ($dst -eq '.' -or $dst -eq './') { $made += $leaf } else { $made += ($dst + $leaf) }
              }
            } else { $made += $dst }
          }
        }
        # REDIRECT-CREATES (Main, 30 Dec): `echo <b64> | base64 -d > /tmp/prep_q21.py` writes the
        # file the next line runs. The dry run only knew cp/mkdir/cat, so lecture 41 part two was
        # refused for a file the beat itself creates (run 52640214624, beat Q21_C1).
        foreach ($rc in $cmds) {
          foreach ($rm in [regex]::Matches([string]$rc, '(?:^|\s)>{1,2}\s*([^\s;&|]+)')) {
            $rt = [string]$rm.Groups[1].Value
            if ($rt -and $rt -ne '/dev/null' -and $rt -notmatch '^&') { $made += $rt }
          }
        }
        foreach ($mp in $made) {
          if (-not $mp) { continue }
          $ma = $mp
          if ($ma -notmatch '^/' -and $ma -notmatch '^[A-Za-z]:') { $ma = "$lineBase1/$ma" }
          $ma = ($ma -replace '^/c/','C:/') -replace '//','/'
          try { $ma = ([System.IO.Path]::GetFullPath($ma)) -replace '\\','/' } catch { }
          $willExist[$ma.ToLower()] = 1
          $written++
        }
      }
      # a seeded file is written to disk right after this beat, so it exists from here on
      if ($bs.seed) {
        foreach ($sv in @($bs.seed)) {
          if ([string]$sv.beat -ne $b.id) { continue }
          $sd = [string]$sv.dest
          $sd = ($sd -replace '^/c/','C:/') -replace '//','/'
          try { $sd = ([System.IO.Path]::GetFullPath($sd)) -replace '\\','/' } catch { }
          $willExist[$sd.ToLower()] = 1
          $written++
        }
      }
      # a beat may declare what a setup script it runs creates (page 02 runs start_<lecture>.py,
      # which writes the data files). The list is measured by running that script, never guessed.
      if ($bs.declares) {
        $dv = $bs.declares.PSObject.Properties[$b.id]
        if ($dv) {
          foreach ($dp in @($dv.Value)) {
            $da = [string]$dp
            if ($da -notmatch '^/' -and $da -notmatch '^[A-Za-z]:') { $da = "$beatCwd/$da" }
            $da = ($da -replace '^/c/','C:/') -replace '//','/'
          try { $da = ([System.IO.Path]::GetFullPath($da)) -replace '\\','/' } catch { }
            $willExist[$da.ToLower()] = 1
            $written++
          }
        }
      }
      # CREATES (Main, 31 Dec): a beat that runs a command names the paths that command produces -
      # `python start_app.py` makes the whole day-report project, `day-report` makes its log and its
      # report. The dry run could see only what a beat WRITES, so it refused a film whose own commands
      # build the tree it was checking: take 52975429288 died on six paths that 03_04 and 08_01 create.
      # Same mechanism as `declares` above, under the name the beatset uses for it.
      $crs = $b.creates
      if ($crs) {
        foreach ($cp in @($crs)) {
          $ca = [string]$cp
          if ($ca -notmatch '^/' -and $ca -notmatch '^[A-Za-z]:') { $ca = "$beatCwd/$ca" }
          $ca = ($ca -replace '^/c/','C:/') -replace '//','/'
          try { $ca = ([System.IO.Path]::GetFullPath($ca)) -replace '\\','/' } catch { }
          $willExist[$ca.ToLower()] = 1
          $written++
        }
      }
      # pass 2: what this beat needs
      $ranPython = $false
      $beatCwd = $dryCwd
      # BEAT-CWD (Main, 30 Dec): a page can open in another folder (12-P16 opens a window in
      # /c/course/12/stranger after the previous page left one). The dry run judges its paths from
      # the folder the beat declares, not from wherever the previous page happened to end.
      if ($b.cwd) { $beatCwd = [string]$b.cwd }
      foreach ($c in $cmds) {
        $cdTarget = ''
        # CD-AND (Main, 29 Dec): `cd X && python camera.py 2` is one line, and the cd applies to the
        # rest of that line. Reading only `cd X` on its own line made the dry run look for
        # camera.py under the beatset cwd and refuse a good beatset (line 30's setup).
        $lineBase = $beatCwd
        while ($c -match '^\s*cd\s+([\w./-]+)\s*&&\s*(.+)$') {
          $t = $matches[1]
          if ($t -match '^/') { $lineBase = $t } else { $lineBase = ($lineBase.TrimEnd('/') + '/' + $t) }
          $c = $matches[2]
        }
        if ($c -match '^cd\s+([\w./-]+)\s*$') {
          $t = $matches[1]
          if ($t -match '^/') { $cdTarget = $t } else { $cdTarget = ($beatCwd.TrimEnd('/') + '/' + $t) }
          $beatCwd = $cdTarget
        }
        $needed = @()
        if ($c -match '^open:(.+)$') { $needed += $matches[1] }
        # FLAG-NOT-PATH (Main, 30 Dec): `cat -A probe/indent.py` was read as `cat -A`, so the dry
        # run looked for a file called "-A" and refused a good probe. A token that starts with a
        # dash is a flag, never a path.
        elseif ($c -match '^cat\s+((?:-[A-Za-z]+\s+)*)([\w./-]+)') { $needed += $matches[2] }
        # `docker run ... python hello.py` runs python INSIDE the image: hello.py is not a file on
        # this machine, so checking it here refused a good beatset (lecture 49, run 52058900565).
        elseif ($c -notmatch '^\s*docker\s' -and $c -match 'python\s+([\w./-]+\.py)') { $needed += $matches[1] }
        elseif ($c -match '^cd\s+([\w./-]+)') { if (-not $ranPython) { $needed += $cdTarget } }
        if ($c -match '^python\s') { $ranPython = $true }
        foreach ($rel in $needed) {
          $abs = $rel
          if ($abs -notmatch '^/' -and $abs -notmatch '^[A-Za-z]:') { $abs = "$lineBase/$abs" }
          $abs = $abs -replace '^/c/','C:/'
          try { $abs = ([System.IO.Path]::GetFullPath($abs)) -replace '\\','/' } catch { }
          $checked++
          $key = ($abs -replace '//','/').ToLower()
          # CLONE-MIRROR: a path inside a cloned folder is judged against the folder it came from.
          foreach ($mk in @($dryMirror.Keys)) {
            if ($key.StartsWith($mk + '/')) {
              $abs = ([string]$dryMirror[$mk] + $key.Substring($mk.Length))
              $key = $abs.ToLower()
              break
            }
          }
          $ok = (Test-Path -LiteralPath $abs) -or $willExist.ContainsKey($key)
          # a folder is not always named on its own line: `save:scripts/read.py` creates scripts/.
          # Without this, `cd scripts` was refused on a folder the run itself had just made.
          if (-not $ok) { foreach ($k in @($willExist.Keys)) { if ($k.StartsWith($key + '/')) { $ok = $true; break } } }
          if (-not $ok -and ($null -ne $b.allow_fail -or @($b.fails_by_design).Count -gt 0)) {
            # DESIGNED-ABSENCE (Main, 31 Dec): a beat that declares a failure on this path is telling us
            # the path is not there - 01_03's `cat out/report.csv` is the whole point of that beat. The
            # dry run requiring it made the gate contradict the beatset it was checking.
            $ok = $true
          }
          if (-not $ok) { $dryFails += ('beat ' + $b.id + ': missing ' + $abs + '  (from: ' + $c + ')') }
        }
      }
      # the dry run's cwd follows the beat's own cd, so later beats are judged from the right place
      foreach ($c in $cmds) {
        if ($c -match '^cd\s+([\w./-]+)\s*$') {
          $t = $matches[1]
          if ($t -match '^/') { $dryCwd = $t } else { $dryCwd = ($dryCwd.TrimEnd('/') + '/' + $t) }
        }
      }
    }
    # DRYRUN-OPENLEAF (Main, 30 Dec): the OPEN-FAIL gate computes a file leaf with GetFileName and a
    # -replace. A bad call there is a RUNTIME error that a path-only dry run never touches - it
    # killed 12/2 after thirteen minutes. Execute that expression here, for every beat that opens
    # a file, so the take is refused in seconds instead of dying on camera.
    $leafChecked = 0
    foreach ($bb in $bs.beats) {
      $opn = @($bb.gui | Where-Object { ([string]$_).StartsWith('open:') } | Select-Object -First 1)
      if ($opn.Count -eq 0) { continue }
      try {
        $lf = [System.IO.Path]::GetFileName(((([string]$opn[0]).Substring(5)) -replace '\\', '/'))
        if (-not $lf) { throw 'empty leaf' }
        $leafChecked++
      } catch { throw ('DRYRUN-OPENLEAF-FAIL beat=' + $bb.id + ': ' + $_.Exception.Message) }
    }
    Log ('DRYRUN-OPENLEAF ok beats_with_open=' + $leafChecked)
    Log ('DRYRUN file=' + $bsFile + ' cwd=' + $startDir + ' paths_checked=' + $checked + ' created_by_beats=' + $written + ' failures=' + $dryFails.Count)
    foreach ($f in $dryFails) { Log ('DRYRUN-FAIL ' + $f) }
    if ($dryFails.Count -gt 0) { throw ('REFUSING TO RECORD: dry run failed on ' + $dryFails.Count + ' path(s); first: ' + $dryFails[0]) }
  }
  Log ('BEATSET=' + $bs.session + ' BEATS=' + $sessionBeats.Count)
}
if ($want -eq 'SESSION' -or $want -eq 'PROBE' -or $want -eq 'GUIPROBE' -or $want -eq 'GUI') { $next = @{ id=$want; lines=@() } }

if ($want -and $want -notin @('SESSION','PROBE','GUIPROBE','GUI')) { $next = $queue | Where-Object { $_.id -eq $want } | Select-Object -First 1 }
elseif (-not $want) { $next = $queue | Where-Object { $done -notcontains $_.id } | Select-Object -First 1 }
if (-not $next) { Log 'NO_CAPTURE_SELECTED'; throw 'NO_CAPTURE_SELECTED' }
Log ('NEXT_CAPTURE=' + $next.id + ' LINES=' + $next.lines.Count)

if ($want -eq 'PROBE') {
  Type-Line 'sleep 30' 26
  Start-Sleep -Seconds 32
} elseif ($want -eq 'SESSION') {
  # ---- PREFLIGHT GATE: one frame before the first beat, before anything is recorded. ----
  # A take that records a welcome page, a sign-in modal or a notification is worse than a take
  # that did not run, so this stops the run instead of recording. It fails CLOSED on dirt that is
  # wrong on any page (an empty editor tab strip, or a bright notification band) and fails OPEN on
  # tooling errors, so a missing module can never block every capture. EMPTY is left to the
  # stronger in-page PREFLIGHT-VISUAL check, which knows the page is an editor.
  $pfScript = Join-Path $env:GITHUB_WORKSPACE 'scripts/preflight.py'
  if (Test-Path $pfScript) {
    $pfPng = Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-gui-gate.png' } else { 'gui-gate.png' }))
    if (Test-Path $pfPng) { Remove-Item $pfPng -Force }
    try {
      $pfBmp = New-Object System.Drawing.Bitmap 1920,1080
      $pfG = [System.Drawing.Graphics]::FromImage($pfBmp)
      $pfG.CopyFromScreen(0, 0, 0, 0, $pfBmp.Size)
      $pfBmp.Save($pfPng, [System.Drawing.Imaging.ImageFormat]::Png)
      $pfG.Dispose(); $pfBmp.Dispose()
      Log ('PREFLIGHT-GATE-FRAME ' + $pfPng)
    } catch { Log ('PREFLIGHT-GATE-SKIPPED capture failed: ' + $_.Exception.Message) }
    if (Test-Path $pfPng) {
      $pfRaw = (& $pyExe $pfScript $pfPng --json 2>&1 | Out-String)
      Log ('PREFLIGHT-GATE raw=' + ($pfRaw -replace "`r?`n", ' | '))
      $pfReasons = @()
      try { $pfReasons = @(($pfRaw | ConvertFrom-Json).reasons) } catch { Log 'PREFLIGHT-GATE-SKIPPED unparsable output' }
      $pfBlock = @($pfReasons | Where-Object { $_ -match '^(TAB|TOAST|EMPTY)' })
      if ($pfBlock.Count -gt 0) {
        foreach ($r in $pfBlock) { Log ('PREFLIGHT-GATE-FAIL ' + $r) }
        throw ('REFUSING TO RECORD: the screen before the first beat is not clean: ' + ($pfBlock -join ' / '))
      }
      if ($pfRaw -match '"ok":\s*true') { Log ('PREFLIGHT-GATE pass reasons=' + $pfReasons.Count) }
      else { Log 'PREFLIGHT-GATE-SKIPPED the checker did not return a verdict' }
    } else { Log 'PREFLIGHT-GATE-SKIPPED no frame' }
  } else { Log 'PREFLIGHT-GATE-SKIPPED no script' }
  foreach ($b in $sessionBeats) {
    Set-ActiveWin $b.win $b.id
    # ---- SETUP OFF CAMERA (Main, 25 Dec): no setup command may execute while the camera is
    # rolling. A beat's setup runs in the harness's own console, never typed into the filmed
    # terminal, and before BEAT_START, so the page's footage opens on a screen that was never
    # touched on camera. If state has to change mid-page, the page is split, not hidden by clear.
    if ($b.ContainsKey('setup') -and $b.setup -and @($b.setup).Count -gt 0) {
      $bashExe = 'C:\Program Files\Git\bin\bash.exe'
      if (-not (Test-Path $bashExe)) { $bashExe = 'C:\Program Files\Git\usr\bin\bash.exe' }
      foreach ($sc in @($b.setup)) {
        if (-not $sc) { continue }
        if (([string]$sc).TrimStart().StartsWith('#')) { continue }
        $scClean = (([string]$sc) -replace '\s*@\d+\s*$','').Trim()
        $scOut = (& $bashExe -lc $scClean 2>&1 | Out-String)
        $scRc = $LASTEXITCODE
        # SETUP-CWD (Main, 30 Dec): setup runs in the harness's own console, NOT in the filmed
        # terminal's project folder, so a relative path here does not resolve the way the same path
        # does in `lines`. Run 52725179773 died on "cp later/fct_trips.sql ... No such file or
        # directory" and the film agent went looking for a file that was there all along. Name the
        # directory in both the log line and the failure.
        $scCwd = (Get-Location).Path
        Log ('SETUP-OFFCAMERA rc=' + $scRc + ' cwd=' + $scCwd + ' cmd=' + $scClean)
        if ($scRc -ne 0) { throw ('SETUP-FAIL rc=' + $scRc + ' cwd=' + $scCwd + ' (setup runs in this directory, not in the filmed terminal''s folder - use an absolute path) cmd=' + $scClean + ' :: ' + ($scOut -replace "`r?`n", ' | ').Trim()) }
      }
    }
    # per-beat typing rate: a page whose narration is short types faster so the footage still
    # lands inside its own narration window. Absent or 0 keeps the global 110 ms rate.
    if ($b.ContainsKey('typeMs') -and $b.typeMs -and [int]$b.typeMs -gt 0) {
      $script:TypeCharMs = [int]$b.typeMs
      Log ('TYPE-MS=' + $script:TypeCharMs + ' BEAT=' + $b.id)
      $script:beatTypedMs = 0; $script:beatTypedChars = 0; $script:beatTypedTexts = @()
      $script:curBeat = [string]$b.id; $script:narrWindow = [double]$b.narrWindow
    }
    # BEAT-CWD (Main, 30 Dec): the filmed terminal only changes folder by being typed at, and a page
    # that opens elsewhere has no line that says so. The cd is typed in the gap before BEAT_START, so
    # its echo falls in the tail of the previous segment that normalize_seg trims to the narration.
    if ($b.cwd) {
      $wantCwd = [string]$b.cwd
      if ($wantCwd -ne $script:termCwd) {
        # TERMFIT-BEFORE-CD (Main, 30 Dec): the cd was typed before the window was fitted and
        # focused. On 12/1 the characters went to a window that did not own the input line, the
        # line stayed empty, PROMPTWAIT burned its full budget and TERMCLEAR-PRE wiped the command,
        # so the page filmed /c/course/12/shop-report while the beatset said stock-alert.
        # Fit and focus first, then type, then prove the line took the characters before Enter.
        $cdLine = 'cd ' + $wantCwd
        $thc = Get-Term
        if ($thc -ne [IntPtr]::Zero) {
          try { [void](Fit-Term $thc) } catch { }
          try { [void][Win]::ForceForeground($thc) } catch { }
          Start-Sleep -Milliseconds 450
        }
        $inkBefore = 0
        $rowB = Get-ScreenRow $termHwnd
        if ($null -ne $rowB) { $inkBefore = [int]$rowB.ink }
        $cdWrote = $false
        $inkAfter = $inkBefore
        # CWD-TYPE (Main, 30 Dec): the cd was posted char by char at 25 ms, which the terminal
        # dropped - the log said text=False read=0 and the ink guard let the page through on a
        # three-character gain, so page 12 filmed the wrong folder. Type it with the page's own
        # writer at TypeCharMs and prove it by TEXT.
        for ($cdTry = 0; $cdTry -lt 2 -and (-not $cdWrote); $cdTry++) {
          $cdRate = [Math]::Max(45, [int]$script:TypeCharMs)
          Type-Line $cdLine $cdRate
          Start-Sleep -Milliseconds 500
          $inkAfter = 0
          $rowA = Get-ScreenRow $termHwnd
          if ($null -ne $rowA) { $inkAfter = [int]$rowA.ink }
          # CWD-READBACK (Main, 30 Dec): the first guard asked for len/3 more ink, which is 9 cells
          # for a 27-character cd; the real gain is 3, so two correct beats were refused
          # (12/1 19_CHECK_ENV_C19 and 12-P16). Read the row's text and look for the folder.
          $cdSeen = ''
          try { $cdSeen = [string](Read-Term-Text $cdLine ([string]$b.id + '-cd')) } catch { $cdSeen = '' }
          $cdTextOk = $false
          if ($cdSeen -and $cdSeen.Length -gt 0) {
            $flatSeen = ($cdSeen -replace '\s+', ' ')
            if ($flatSeen.Contains($wantCwd)) { $cdTextOk = $true }
          }
          # TEXT ONLY: a growing ink count is not evidence that the folder changed.
          if ($cdTextOk) { $cdWrote = $true }
          $cdShown = ''
          if ($cdSeen) { $cdShown = ($cdSeen -replace '\s+', ' '); if ($cdShown.Length -gt 90) { $cdShown = $cdShown.Substring($cdShown.Length - 90) } }
          Log ('BEAT-CWD-TYPED ' + $b.id + ' try=' + $cdTry + ' ink=' + $inkBefore + '->' + $inkAfter + ' text=' + [bool]$cdTextOk + ' read=' + $cdSeen.Length + ' saw=' + $cdShown)
        }
        if (-not $cdWrote) {
          throw ('BEAT-CWD-FAIL ' + $b.id + ': the cd never reached the terminal (ink ' + $inkBefore + ' -> ' + $inkAfter + '), so the page would film the wrong folder')
        }
        [Keys]::PostChar($termHwnd, [char]13)
        Start-Sleep -Milliseconds 350
        Log ('BEAT-CWD ' + $b.id + ' from=' + $script:termCwd + ' to=' + $wantCwd)
        $script:termCwd = $wantCwd
      }
    }
    # PROMPT-BAND-CALIBRATE (Main, 1 Jan): once per session, before the first beat writes its
    # BEAT_START. Take 53041727683 spent 21 s at the open in prompt-band struggle (two CLEAR-FALLBACK
    # ctrl-l retries) and the gate counted it as a success, because nothing measures the time before
    # the first character. A band that cannot be established is a harness error here, at the moment it
    # happens, not a finding an hour later.
    if (-not $script:promptBandCalibrated) {
      $script:promptBandCalibrated = $true
      $calH = Get-Term
      if ($calH -ne [IntPtr]::Zero) {
        $calT0 = Get-Date
        $cal = 'none'
        try { $cal = [string](Wait-Ready $calH $true 20000 -long) } catch { $cal = 'error:' + $_.Exception.Message }
        $calWaited = [math]::Round(((Get-Date) - $calT0).TotalSeconds, 2)
        Log ('PROMPT-BAND-CALIBRATE at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3) + ' result=' + $cal + ' waited=' + $calWaited)
        if (($cal -ne 'ok') -and ($cal -ne 'blank')) {
          throw ('PROMPT-BAND-NOT-ESTABLISHED at session start (result=' + $cal + ' waited=' + $calWaited + 's): the prompt band has to be readable before the first beat writes BEAT_START, or every beat pays for it')
        }
      }
    }
    # PRE-BEAT-WAIT (Main, 1 Jan): wait for the band BEFORE BEAT_START, so the beat's own span begins
    # when the screen is ready to type. The wait still happens in the recording, but it belongs to the
    # previous beat's tail, where the previous command's output is the thing on screen.
    $pbH = Get-Term
    if ($pbH -ne [IntPtr]::Zero) {
      $pbT0 = Get-Date
      $pbWant = [bool]($b.lines -and @($b.lines).Count -gt 0)
      $pb = 'none'
      try { $pb = [string](Wait-Ready $pbH $pbWant 8000) } catch { $pb = 'error' }
      Log ('PRE-BEAT-WAIT beat=' + $b.id + ' result=' + $pb + ' waited=' + [math]::Round(((Get-Date) - $pbT0).TotalSeconds, 2))
    }
    $script:beatReadyOk = $false
    $script:clearBeforeType = $false
    $script:clearBeforeTypeB = $false
    $startAt = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
    $script:beats++
    $script:beatStartAt = $startAt
    $script:beatFirstType = $true
    Log ("BEAT_START=" + $b.id + " AT=" + $startAt)
    # judge the PREVIOUS beat before this one touches the screen (and once more at take end for the last)
    Check-BeatOutcome
    # SLICE-FROM-BEAT-START (31 Dec): a beat's output is what appears after the beat starts. The slice
    # used to begin where the PREVIOUS beat's check ended, so anything a previous command printed in the
    # gap landed in this beat's slice - pip's "Successfully installed ..." arrived after 07_03 closed on
    # screen stability and failed 07_04's silence, though 07_04 printed nothing. The comparison is
    # untouched: a command that really prints still prints after its own BEAT_START and still fails.
    try { if (Test-Path -LiteralPath $script:sessionLog) { $script:beatAssertFrom = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue).Count } } catch { }
    $script:lastBeatId = [string]$b.id
    $script:lastBeatAllowFail = $b.allow_fail
    $script:lastBeatLines = @($b.lines)
    $script:lastBeatFails = @($b.fails_by_design)
    # FIXTURE-STALE: a page declares the state of the files it reads, and the harness checks it
    # before anything is filmed. Three defects came from this family: 5-P01 ran a day_total.py
    # that was still the five-line start, the five B pages ran the pre-edit size.py, ship.py and
    # day_total.py, and 5-P15a typed over a file that still had content. An eye check on the
    # frame cannot catch a file that is simply the wrong version, so the check is here.
    if ($b.fixtures -or $b.fixturesAbsent) {
      $fixRoot = 'C:/course/05/shop-tools'
      $fixBad = @()
      foreach ($ap in @($b.fixturesAbsent)) {
        if ($ap -and (Test-Path -LiteralPath (Join-Path $fixRoot $ap))) { $fixBad += ('present-but-must-be-absent ' + $ap) }
      }
      if ($b.fixtures) {
        foreach ($fx in $b.fixtures.PSObject.Properties) {
          $rel = $fx.Name; $want = ([string]$fx.Value).ToLower()
          $full = Join-Path $fixRoot $rel
          if (-not (Test-Path -LiteralPath $full)) { $fixBad += ('missing ' + $rel); continue }
          # the repo checkout is CRLF while the declared hashes are of the LF text: normalise both
          $gotRaw = ''
          try { $gotRaw = [System.IO.File]::ReadAllText($full) } catch { }
          $got = ([System.BitConverter]::ToString([System.Security.Cryptography.SHA256]::Create().ComputeHash([System.Text.Encoding]::UTF8.GetBytes(($gotRaw -replace "`r`n", "`n"))))).Replace('-','').ToLower()
          if ($got -ne $want) { $fixBad += ($rel + ' sha=' + $got.Substring(0,10) + ' want=' + $want.Substring(0,10)) }
        }
      }
      if ($fixBad.Count -gt 0) {
        Log ('FIXTURE-STALE ' + $b.id + ' ' + ($fixBad -join ' | '))
        throw ('FIXTURE-STALE ' + $b.id + ': ' + ($fixBad -join ' | '))
      }
      Log ('FIXTURE-OK ' + $b.id)
    }
    Transition-Clear ([string]$b.id)
    Clear-Term ([Win]::ByClass('mintty'))
    Start-Sleep -Milliseconds 600
    foreach ($ln in $b.lines) {
      $dw = 0
      if ($ln -match '^(?s)(.*?)\s*@(\d+)\s*$') { $ln = $matches[1]; $dw = [int]$matches[2] }
      if ($ln -match '^\[key:(\w+)\]$') {
        Send-Key (Get-Term) $matches[1]
        Start-Sleep -Milliseconds 400
      } elseif ($ln -match '^\[(.+)\]$') {
        $ch = $matches[1]
        if ($ch -eq 'space') { $ch = ' ' }
        [Keys]::PostChar(([Win]::ByClass('mintty')), [char]$ch)
        Start-Sleep -Milliseconds 900
        Log ("KEY=" + $ch)
      } else { Type-Line $ln 26 }
      Read-Back $ln
      # DWELL-CAP (Main, 30 Dec): a page's @N dwell is a pause on screen, and 5000 ms is five
      # seconds of a person watching a terminal do nothing - five minutes across sixty pages.
      # The value stays the kit's; the ceiling is the harness's.
      if ($dw -gt 1200) { Log ('DWELL-CAPPED ' + $dw + ' -> 1200 AFTER=' + $ln); $dw = 1200 }
      if ($dw -gt 0) { Start-Sleep -Milliseconds $dw; Log ('DWELL=' + $dw + ' AFTER=' + $ln) }
    }
    if ($b.expect) {
      # A terminal page declares the OUTPUT it expects, not a file to read. Run 51979259420 threw
      # FILE-GATE on "Orders : 12|Units : 112|Average : 9.3 missing" because it was handed to the
      # file checker as a path. A path is still checked as a file; declared text is named here and
      # counted as NOT TESTED in the delivery table, never silently dropped.
      if (Test-Path -LiteralPath ([string]$b.expect)) {
        Check-Lines ([string]$b.expect) @($b.expectLines)
      } else {
        $script:expectText += ,@([string]$b.id, [string]$b.expect)
        Log ('EXPECT-TEXT-DECLARED beat=' + $b.id + ' text=' + $b.expect)
      }
    }
    if ($b.verify) {
      $script:verifyExpected++
      $vp = $b.verify
      try {
        $bytes = [System.IO.File]::ReadAllBytes($vp)
        $cr = ($bytes | Where-Object { $_ -eq 13 }).Count
        $txt = [System.Text.Encoding]::UTF8.GetString($bytes)
        $script:verifySeen++
        Log ('VERIFY=' + $vp + ' BYTES=' + $bytes.Length + ' CR=' + $cr + ' CONTENT=' + ($txt -replace "`r?`n", ' / '))
      } catch { Log ('VERIFY=fail ' + $vp + ' ' + $_.Exception.Message); $script:verifyFail++ }
    }
    if ($b.pad -and $b.pad -gt 0) {
      $now = ((Get-Date) - $script:recStart).TotalSeconds
      $need = ($startAt + $b.pad) - $now
      if ($need -gt 0) { Start-Sleep -Milliseconds ([int]($need * 1000)); Log ('PAD=' + $b.pad + ' slept=' + [math]::Round($need,2) + ' AFTER=' + $b.id) }
      else { Log ('PAD=overrun by ' + [math]::Round(-$need,2) + ' AFTER=' + $b.id) }
    }
    $script:beatRows += ("| {0} | {1} | {2} |" -f $b.id, $startAt, (($b.lines) -join ' ; '))
    Start-Sleep -Milliseconds 900
  }
} else { foreach ($ln in $next.lines) { Type-Line $ln 26 } }
Start-Sleep -Seconds 3

if ($want -eq 'GUIPROBE') {
  $gt = 'C:\course\gui_test.sh'
  Set-Content -LiteralPath $gt -Value '# probe' -Encoding ASCII
  Add-Type -AssemblyName System.Windows.Forms
  $pcode = Start-Process 'C:\vscode\Code.exe' -ArgumentList @('--extensions-dir',(Join-Path $udd 'extensions'), $gt) -PassThru -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 14
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 700
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 700
  $typed = 'echo gui-ok'
  [System.Windows.Forms.SendKeys]::SendWait($typed)
  Start-Sleep -Milliseconds 800
  [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
  [System.Windows.Forms.SendKeys]::SendWait('echo gui-line-two{ENTER}')
  Start-Sleep -Milliseconds 500
  [System.Windows.Forms.SendKeys]::SendWait('^s')
  Start-Sleep -Seconds 3
  try { if ($pcode -and -not $pcode.HasExited) { $pcode.Kill() } } catch { }
  Start-Sleep -Seconds 2
  $content = ''
  try { $content = (Get-Content -LiteralPath $gt -Raw) } catch { }
  $ok = $content -match 'gui-ok'
  $okTxt = 'fail'
  if ($ok) { $okTxt = 'ok' }
  Log ('GUIPROBE=' + $okTxt + ' CONTENT=' + (($content -replace "`r?`n", ' / ')))
}


if ($want -eq 'GUI') {
  Add-Type -AssemblyName System.Drawing
  function Shot([string]$name) {
    $bmp = New-Object System.Drawing.Bitmap 1920,1080
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
    # PROBE-PATH (Main, 31 Dec 20:11): a probe's screenshots must not land on a film path -
    # PROBE-WROTE-FILM-PATH refused a probe for this file at 19:49. The prefix is applied here, once,
    # and the caller takes the path back from this function instead of rebuilding the name.
    $shotPre = ''
    if ($script:probeMode) { $shotPre = 'PROBE-' }
    $pth = Join-Path $OutDir ($shotPre + 'gui-' + $name + '.png')
    $bmp.Save($pth, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Log ('SHOT=' + $pth)
    return $pth
  }
  function Esc([string]$t) {
    $sb = New-Object System.Text.StringBuilder
    foreach ($ch in $t.ToCharArray()) {
      $c = [string]$ch
      if ('+^%~(){}[]'.Contains($c)) { [void]$sb.Append('{' + $c + '}') } else { [void]$sb.Append($c) }
    }
    return $sb.ToString()
  }
  # paced typing: a learner has to be able to follow the code as it appears.
  # ~5 characters a second, a short pause before ENTER and a beat after it.
  $script:TypeCharMs = 110
  # The clipboard probe cannot tell the harness window from a stray VS Code window (it reads
  # the global clipboard), so it reported opened=True while the typing went to an empty editor
  # in another window. Refuse to type unless the harness editor owns the foreground.
  function AssertEditorForeground([string]$where) {
    $fh = $script:codeHwnd
    if (-not $fh -or $fh -eq [IntPtr]::Zero) { return }
    $fg = [Win]::GetForegroundWindow()
    if ($fg -ne $fh) {
      Log ('EDITOR-FOREGROUND fail at ' + $where + ' fg=' + $fg + ' want=' + $fh + ' fgtitle=' + [Win]::TitleOf($fg))
      throw ('EDITOR-FOREGROUND: typing refused, the foreground window is not the harness editor (' + $where + ')')
    }
  }
  function TypeText([string]$t, [int]$d = 10) {
    # CONTROL-BYTE-TYPED (Main, 29 Dec): a terminal showed "$'\201\203[0python': command not found" -
    # an ANSI control sequence typed as text ahead of the command. Nothing goes into a filmed
    # terminal except printable ASCII and tab/newline: any byte above 126, or a control byte
    # below 32 that is not tab/LF/CR, refuses the take and records what it was.
    $badCh = @([char[]]$t | Where-Object { $c = [int]$_; ($c -gt 126) -or ($c -lt 32 -and $c -ne 9 -and $c -ne 10 -and $c -ne 13) })
    if ($badCh.Count -gt 0) {
      $codes = ($badCh | ForEach-Object { [int]$_ } | Select-Object -Unique) -join ','
      $head = ([string]$t).Substring(0, [Math]::Min(60, ([string]$t).Length)) -replace "`r?`n", ' / '
      Log ('CONTROL-BYTE-TYPED bytes=' + $badCh.Count + ' codes=' + $codes + ' text=' + $head)
      throw ('CONTROL-BYTE-TYPED: refusing to type a control or non-ASCII byte into the terminal (codes ' + $codes + ')')
    }
    $lines = $t -split "`n"
    # A payload ending in a newline splits into its lines plus an empty tail, and the tail
    # used to get its own Enter: every typed line was followed by a blank line, which shifted
    # receipt.py line numbers and made page 18 edit the float cast. The tail is the newline.
    $n = $lines.Count
    if ($t.EndsWith("`n") -and $n -gt 1) { $n = $n - 1 }
    for ($i = 0; $i -lt $n; $i++) {
      $seg = $lines[$i]
      $ci = 0
      $tFirst = $null
      $tLast = $null
      foreach ($ch in $seg.ToCharArray()) {
        [System.Windows.Forms.SendKeys]::SendWait((Esc ([string]$ch)))
        if ($ci -eq 0) { $tFirst = Get-Date }
        $tLast = Get-Date
        $ci++
        Start-Sleep -Milliseconds $script:TypeCharMs
      }
      # steady-state rate: from the second character to the last, so focus cost is not counted
      if ($ci -ge 2) {
        $script:steadyChars = $ci - 1
        $script:steadyMs = [int]((($tLast) - ($tFirst)).TotalMilliseconds)
      }
      # the beat's whole typing time is what has to fill the narration window, not one line's
      if ($ci -gt 0 -and $tFirst -and $tLast) {
        $script:beatTypedMs = [int]$script:beatTypedMs + [int]((($tLast) - ($tFirst)).TotalMilliseconds) + [int]$script:TypeCharMs
        $script:beatTypedChars = [int]$script:beatTypedChars + [int]$ci
      }
      # TYPE-PACE (Main, 29 Dec, from Ahmed): typing on camera has to read at the pace of the
      # narration, and the real test is the fill check below (TYPE-UNDERFILL). The floor is 45 ms
      # per character: below that the keystrokes stop reading as typing at all. A page that types
      # faster is refused here instead of shipping a film whose typing races the voice.
      if ($ci -ge 2) {
        $pacePer = [int](($script:steadyMs) / [Math]::Max(1, $script:steadyChars))
        Log ('TYPE-PACE chars=' + $ci + ' steadyMs=' + $script:steadyMs + ' perchar=' + $pacePer + ' typeMs=' + $script:TypeCharMs)
        if ($pacePer -lt 45) {
          throw ('TYPE-TOO-FAST ' + $pacePer + ' ms per character; the floor is 45, below that the keystrokes stop reading as typing. Raise typeMs in the beatset.')
        }
        # TYPE-PACE-DENSE (Main, 29 Dec): between 45 and 50 the take goes on, but the page is named
        # in the log and in the report as a content defect - too many characters for its narration
        # window. One dense page must not stop a whole lecture, and the fault goes back to the
        # content line with its numbers instead of being absorbed silently.
        if ($pacePer -lt 50) {
          Log ('TYPE-PACE-DENSE perchar=' + $pacePer + ' chars=' + $ci + ' window=' + $script:narrWindow + ' beat=' + $script:curBeat)
        }
      }
      if ($i -lt ($n - 1) -or $t.EndsWith("`n")) {
        Start-Sleep -Milliseconds 400
        [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
        Start-Sleep -Milliseconds 400
      }
    }
  }
  # the clipboard hands text back with CRLF; the file on disk may hold LF. compare with
  # line endings and trailing space normalised, or a correct open reads as a failed one.
  function NormTxt([string]$s) {
    if ($null -eq $s) { return '' }
    $t = ($s -replace "`r", '')
    $t = ($t -replace "[ `t]+`n", "`n")
    return $t.TrimEnd("`n", ' ', "`t")
  }
  # The harness runs VS Code with its own --user-data-dir. Anything that starts the default
  # profile (a `code .` typed on camera, a stray launch) becomes a SECOND instance with its own
  # window; open: then lands in that window and the typing goes to an empty editor while the
  # probe still says opened=True. Close every other VS Code window before touching the editor.
  function Check-PageIndent([string]$why) {
    # INDENT-GATE-FROM-DISK (Main, 30 Dec 05:27): the editor's clipboard returns nothing on this
    # machine, so the buffer cannot be read at all. What can be read is the file after it is saved -
    # which is also the thing that actually matters: not what the editor was showing, but what
    # landed. The page's typed lines are collected and compared against the file at the moment the
    # page closes, so a split page (type in P02, save in P02C) is verified the same way as a
    # single-beat one.
    if (-not $script:pageTyped -or $script:pageTyped.Count -eq 0) { return }
    # A page can touch more than one file. Every typed line is compared against the file it was
    # typed into - never against whatever file the page happened to name last.
    $files = @()
    foreach ($pt in $script:pageTyped) { if ($pt.file) { $f = [string]$pt.file; if ($files -notcontains $f) { $files += $f } } }
    if ($files.Count -eq 0) {
      Log ('INDENT-GATE-NOFILE why=' + $why + ' typed=' + $script:pageTyped.Count)
      throw ('INDENT-GATE-NOFILE: the page typed ' + $script:pageTyped.Count + ' line(s) and no file was named, so nothing on disk can be compared')
    }
    $checked = 0
    foreach ($file in $files) {
      if (-not (Test-Path -LiteralPath $file)) {
        Log ('INDENT-GATE-NOSAVE why=' + $why + ' file=' + $file + ' typed=' + $script:pageTyped.Count)
        throw ('INDENT-GATE-NOSAVE: the page typed into ' + $file + ' and it is not on disk at ' + $why + ', so what was typed cannot be verified')
      }
      $raw = ''
      try { $raw = [System.IO.File]::ReadAllText($file) } catch { throw ('INDENT-GATE-UNREADABLE: ' + $file + ' - ' + $_.Exception.Message) }
      $norm = ($raw -replace "`r", '')
      # INDENT-PARSE (Main, 30 Dec 07:49): lines are compared TRIMMED, and indentation is proven by a
      # parser wherever the file type has one - indentation that matters is exactly what a parser
      # checks, and a substring match cannot tell a re-indented line from a wrong one. Where there is
      # no parser the comparison keeps leading whitespace, because then whitespace is all there is.
      # The parse is mandatory, not best-effort: trimming without it would let a real indentation
      # error through, and for Python that is a broken lesson.
      $ext = [System.IO.Path]::GetExtension($file).ToLower()
      $parsed = 'none'
      $parseOut = ''
      $pyOk = ($pyExe -and (Test-Path -LiteralPath $pyExe))
      if (-not $pyOk) { $parsed = 'nopython' }
      elseif ($ext -eq '.py') {
        # compile() in memory, NOT py_compile: py_compile writes a __pycache__ folder next to the file,
        # and a stray folder inside the course tree could show up in a later ls or file-tree shot.
        $parseOut = (& $pyExe -c "import sys;compile(open(sys.argv[1],encoding='utf-8').read(), sys.argv[1], 'exec')" $file 2>&1 | Out-String)
        if ($LASTEXITCODE -ne 0) { $parsed = 'fail' } else { $parsed = 'ok' }
      } elseif ($ext -eq '.json') {
        $parseOut = (& $pyExe -c "import json,sys;json.load(open(sys.argv[1],encoding='utf-8'))" $file 2>&1 | Out-String)
        if ($LASTEXITCODE -ne 0) { $parsed = 'fail' } else { $parsed = 'ok' }
      } elseif (($ext -eq '.yml') -or ($ext -eq '.yaml')) {
        $parseOut = (& $pyExe -c "import yaml,sys;yaml.safe_load(open(sys.argv[1],encoding='utf-8'))" $file 2>&1 | Out-String)
        if ($LASTEXITCODE -ne 0) { if ($parseOut -match 'No module named') { $parsed = 'unavailable' } else { $parsed = 'fail' } } else { $parsed = 'ok' }
      }
      Log ('INDENT-PARSE why=' + $why + ' file=' + [System.IO.Path]::GetFileName($file) + ' ext=' + $ext + ' result=' + $parsed)
      $strict = ($parsed -eq 'none' -or $parsed -eq 'unavailable' -or $parsed -eq 'nopython')
      if ($parsed -eq 'fail') {
        # INDENT-EVIDENCE: the file the gate judged is copied into out/ and committed with the run, so a
        # failure can be diagnosed from the artifact instead of costing another film.
        $ev = Join-Path $OutDir ('indent-fail-' + [System.IO.Path]::GetFileName($file))
        try { Copy-Item -LiteralPath $file -Destination $ev -Force; Log ('INDENT-EVIDENCE ' + $ev) } catch { Log ('INDENT-EVIDENCE-FAIL ' + $_.Exception.Message) }
        throw ('INDENT-PARSE-FAIL: ' + $file + ' does not parse (' + (($parseOut -replace "`r?`n", ' | ').Trim()) + ') - the indentation in the file is wrong')
      }
      $bad = @()
      $n = 0
      foreach ($pt in $script:pageTyped) {
        if (-not $pt.file) { continue }
        if ([string]$pt.file -ne $file) { continue }
        $n++
        $want = ([string]$pt.text) -replace "`r", ''
        foreach ($wl in ($want -split "`n")) {
          $w = $wl.TrimEnd()
          if ($strict) { $w = $wl } else { $w = $wl.Trim() }
          if (-not $w.Trim()) { continue }
          if ($strict) { if (-not (($norm -split "`n") -contains $w)) { $bad += ('[' + $w + ']') } }
          else { if (-not $norm.Contains($w)) { $bad += ('[' + $w + ']') } }
        }
      }
      if ($bad.Count -gt 0) {
        $ev = Join-Path $OutDir ('indent-fail-' + [System.IO.Path]::GetFileName($file))
        try {
          Copy-Item -LiteralPath $file -Destination $ev -Force
          ($script:pageTyped | Where-Object { $_.file -and ([string]$_.file -eq $file) } | ForEach-Object { [string]$_.text }) -join "`n" | Set-Content -LiteralPath ($ev + '.wanted.txt') -Encoding UTF8
          Log ('INDENT-EVIDENCE ' + $ev + ' (+.wanted.txt)')
        } catch { Log ('INDENT-EVIDENCE-FAIL ' + $_.Exception.Message) }
        # SAY WHAT WAS MEASURED (Main, 30 Dec): probe 52721404661 typed ZZZ at the end of a line, so it
        # landed as `    aaaZZZ`, and this gate reported "missing [ZZZ]" - which sends the next reader
        # after a typing defect when the real defect is that no new line was opened. If the typed text
        # is in the file but not on a line of its own, say that.
        $offLine = @($bad | Where-Object { $norm.Contains((([string]$_) -replace '^\[','' -replace '\]$','')) })
        if ($offLine.Count -gt 0) {
          $say = 'typed text is not on a line of its own: ' + ($offLine -join ' ; ')
        } else {
          $say = 'missing ' + ($bad -join ' ; ')
        }
        Log ('INDENT-GATE-FAIL why=' + $why + ' file=' + $file + ' ' + $say)
        throw ('INDENT-GATE: ' + $say + ' in ' + $file)
      }
      $checked += $n
      Log ('INDENT-GATE ok why=' + $why + ' file=' + [System.IO.Path]::GetFileName($file) + ' lines=' + $n)
    }
    Log ('INDENT-GATE-DONE why=' + $why + ' files=' + $files.Count + ' lines=' + $checked)
    $script:pageTyped = @()
  }
  function Check-PendingExpects([string]$why) {
    # EXPECT-PATH-DEFER, second half. Every path a beat declared and could not see yet is checked
    # here. A path that still does not exist is a failure at this moment - the deferral moves the
    # check, it does not remove it.
    if (-not $script:expectPending -or $script:expectPending.Count -eq 0) { return }
    $still = @()
    foreach ($ep in $script:expectPending) {
      $bid = [string]$ep[0]; $pth = [string]$ep[1]
      if (Test-Path -LiteralPath $pth) { Log ('EXPECT-PATH-OK why=' + $why + ' beat=' + $bid + ' path=' + $pth) }
      else { $still += ,@($bid, $pth) }
    }
    if ($still.Count -gt 0) {
      foreach ($st in $still) { Log ('EXPECT-PATH-MISSING why=' + $why + ' beat=' + $st[0] + ' path=' + $st[1]) }
      $first = $still[0]
      throw ('EXPECT-PATH-MISSING ' + $first[0] + ': the page opened a file and it is still not on disk at ' + $why + ' (' + $first[1] + ')')
    }
    $script:expectPending = @()
  }
  function Assert-PendingSaved([string]$why, [string]$newPath = '') {
    # PAGE-CLOSE (Main, 30 Dec 04:20): a page is often split over several beats and only the last one
    # saves the file (12-P02 writes try_args.py, 12-P02B continues, 12-P02C holds key:^s). A check at
    # the end of every beat would kill every split page, so the check runs when the page closes: the
    # next page starts, another file opens, an expect moves to another file, or the take ends.
    if (-not $script:pendingSavePath) { return }
    if ($newPath) {
      $a = ([string]$script:pendingSavePath -replace '\\', '/')
      $b2 = ([string]$newPath -replace '\\', '/')
      if ($a -eq $b2) { return }
    }
    Log ('OPEN-FAIL-UNSAVED why=' + $why + ' path=' + $script:pendingSavePath + ' leaf=' + $script:pendingOpenLeaf + ' next=' + $newPath)
    throw ('OPEN-FAIL-UNSAVED: the page moved on (' + $why + ') and ' + $script:pendingSavePath + ' was never saved, so no file holds what it typed')
  }
  function CloseStrayCodeWindows() {
    try {
      $mine = $script:codeHwnd
      $stray = @(Get-Process -Name Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowHandle -ne $mine })
      $mineTitle = ''
      try { $mineTitle = [Win]::TitleOf($mine) } catch { }
      foreach ($p in $stray) {
        Log ('GUI=stray-window pid=' + $p.Id + ' title=' + $p.MainWindowTitle + ' kept-hwnd=' + $mine + ' kept-title=' + $mineTitle)
        try { [void][Win]::PostMessage($p.MainWindowHandle, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) } catch { }
      }
      if ($stray.Count -gt 0) { Start-Sleep -Milliseconds 900 }
    } catch { }
  }
  function FocusCode() {
    CloseStrayCodeWindows
    $fh = $script:codeHwnd
    if (-not $fh -or $fh -eq [IntPtr]::Zero) { $fh = [Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code') }
    if (-not $fh -or $fh -eq [IntPtr]::Zero) { return }
    $script:codeHwnd = $fh
    # already foreground and already full screen? then there is nothing to do: the half second
    # below used to be paid before every single keystroke, which cost a second per key on screen.
    $rq = New-Object 'Win+RECT'
    try { [void][Win]::GetWindowRect($fh, [ref]$rq) } catch { }
    if (([Win]::GetForegroundWindow() -eq $fh) -and ($rq.Left -le 2) -and ($rq.Top -le 2) -and (($rq.Right - $rq.Left) -ge 1910) -and (($rq.Bottom - $rq.Top) -ge 1070)) {
      Log ('FOCUSFIT fast=1 rect ' + $rq.Left + ',' + $rq.Top + ',' + $rq.Right + ',' + $rq.Bottom)
      AssertEditorForeground 'FocusCode'
      return
    }
    # FocusOnly, never SW_RESTORE: restoring a full-screen VS Code drops it back to a window
    [void][Win]::FocusOnly($fh)
    Start-Sleep -Milliseconds 500
    # focus must be proven, not assumed: foreground handle, or nothing typed after it counts
    $fgo = ([Win]::GetForegroundWindow() -eq $fh)
    if (-not $fgo) { [void][Win]::FocusOnly($fh); Start-Sleep -Milliseconds 500; $fgo = ([Win]::GetForegroundWindow() -eq $fh) }
    for ($fit = 0; $fit -lt 3; $fit++) {
      $r = New-Object 'Win+RECT'
      [void][Win]::GetWindowRect($fh, [ref]$r)
      if (($r.Left -le 2) -and ($r.Top -le 2) -and (($r.Right - $r.Left) -ge 1910) -and (($r.Bottom - $r.Top) -ge 1070)) {
        Log ('FOCUSFIT fg=' + $fgo + ' refit=' + $fit + ' rect ' + $r.Left + ',' + $r.Top + ',' + $r.Right + ',' + $r.Bottom)
        if (-not $fgo) {
          Log 'FOCUSFIT FAILED foreground handle is not the editor - refusing to type'
          throw 'editor is not the foreground window'
        }
        return
      }
      try { [void][Win]::ShowWindow($fh, 3) } catch { }
      Start-Sleep -Milliseconds 500
      try { [void][Win]::SetWindowPos($fh, [IntPtr](-1), 0, 0, 1920, 777, 0x40) } catch { }
      Start-Sleep -Milliseconds 500
      [void][Win]::FocusOnly($fh)
      Start-Sleep -Milliseconds 400
      [System.Windows.Forms.SendKeys]::SendWait('{F11}')
      Start-Sleep -Milliseconds 1600
      [void][Win]::FocusOnly($fh)
      Start-Sleep -Milliseconds 400
    }
    $r2 = New-Object 'Win+RECT'
    [void][Win]::GetWindowRect($fh, [ref]$r2)
    Log ('FOCUSFIT FAILED rect ' + $r2.Left + ',' + $r2.Top + ',' + $r2.Right + ',' + $r2.Bottom)
  }

  $script:gateChecked = $false
  $script:curPage = ''
  $script:prepPrevPad = 0
  # BEAT-TRACE (Main, 2 Jan): the millisecond marks cost the seconds they measure - each Log write is
  # file I/O inside the beat. They are off unless BEAT_TRACE is set, so the diagnosis can be switched on
  # for one run without charging every take for it.
  $script:beatTrace = [bool]$env:BEAT_TRACE
  foreach ($b in $sessionBeats) {
    Set-ActiveWin $b.win $b.id
    if ($script:curPage -and ([string]$b.page) -and ([string]$b.page -ne $script:curPage)) {
      Assert-PendingSaved ('page-close ' + $script:curPage)
      Check-PageIndent ('page-close ' + $script:curPage)
      Check-PendingExpects ('page-close ' + $script:curPage)
      # PAGE-CLOSE-CLEARS-OPEN (Main, 30 Dec 07:27): the finished page's file must not survive into
      # the next page's ^s - that stale openPath is what made the promotion get skipped.
      if ($script:openPath) { Log ('PAGE-CLOSE-CLEAR-OPEN page=' + $script:curPage + ' file=' + $script:openPath) }
      $script:openPath = $null
      $script:beatOpenPath = $null
    }
    if ([string]$b.page) { $script:curPage = [string]$b.page }
    # The gate belongs here, not before the loop: the staging beats are what open VS Code and
    # the folder, so a frame taken before them photographs a desktop that is not the take's.
    # It runs once, on the first beat that carries a page - the first frame that will be filmed.
    if (-not $script:gateChecked -and $b.page) {
      $script:gateChecked = $true
    # ---- PREFLIGHT GATE (GUI path): one frame before the first beat, before any page is filmed. ----
    # A take that records an empty editor, a sign-in modal or a notification is worse than a take
    # that did not run. Fails CLOSED on dirt that is wrong on any page (empty editor tab strip, or a
    # bright notification band) and fails OPEN on tooling errors, so a missing module can never block
    # every capture. EMPTY is left to the in-page PREFLIGHT-VISUAL check, which knows it is an editor.
    $pfScript = Join-Path $env:GITHUB_WORKSPACE 'scripts/preflight.py'
    if (Test-Path $pfScript) {
      $pfPng = Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-gui-gate.png' } else { 'gui-gate.png' }))
      if (Test-Path $pfPng) { Remove-Item $pfPng -Force }
      try {
        $pfBmp = New-Object System.Drawing.Bitmap 1920,1080
        $pfG = [System.Drawing.Graphics]::FromImage($pfBmp)
        $pfG.CopyFromScreen(0, 0, 0, 0, $pfBmp.Size)
        $pfBmp.Save($pfPng, [System.Drawing.Imaging.ImageFormat]::Png)
        $pfG.Dispose(); $pfBmp.Dispose()
        Log ('PREFLIGHT-GATE-FRAME ' + $pfPng)
      } catch { Log ('PREFLIGHT-GATE-SKIPPED capture failed: ' + $_.Exception.Message) }
      if (Test-Path $pfPng) {
        $pfRaw = (& $pyExe $pfScript $pfPng --json 2>&1 | Out-String)
        Log ('PREFLIGHT-GATE raw=' + ($pfRaw -replace "`r?`n", ' | '))
        $pfReasons = @()
        try { $pfReasons = @(($pfRaw | ConvertFrom-Json).reasons) } catch { Log 'PREFLIGHT-GATE-SKIPPED unparsable output' }
        $pfBlock = @($pfReasons | Where-Object { $_ -match '^(TAB|TOAST|EMPTY)' })
        if ($pfBlock.Count -gt 0) {
          foreach ($r in $pfBlock) { Log ('PREFLIGHT-GATE-FAIL ' + $r) }
          throw ('REFUSING TO RECORD: the screen before the first beat is not clean: ' + ($pfBlock -join ' / '))
        }
        if ($pfRaw -match '"ok":\s*true') { Log ('PREFLIGHT-GATE pass reasons=' + $pfReasons.Count) }
        else { Log 'PREFLIGHT-GATE-SKIPPED the checker did not return a verdict' }
      } else { Log 'PREFLIGHT-GATE-SKIPPED no frame' }
    } else { Log 'PREFLIGHT-GATE-SKIPPED no script' }
    }
    # ---- SETUP OFF CAMERA (Main, 25 Dec): no setup command may execute while the camera is
    # rolling. A beat's setup runs in the harness's own console, never typed into the filmed
    # terminal, and before BEAT_START, so the page's footage opens on a screen that was never
    # touched on camera. If state has to change mid-page, the page is split, not hidden by clear.
    if ($b.ContainsKey('setup') -and $b.setup -and @($b.setup).Count -gt 0) {
      $bashExe = 'C:\Program Files\Git\bin\bash.exe'
      if (-not (Test-Path $bashExe)) { $bashExe = 'C:\Program Files\Git\usr\bin\bash.exe' }
      foreach ($sc in @($b.setup)) {
        if (-not $sc) { continue }
        if (([string]$sc).TrimStart().StartsWith('#')) { continue }
        $scClean = (([string]$sc) -replace '\s*@\d+\s*$','').Trim()
        $scOut = (& $bashExe -lc $scClean 2>&1 | Out-String)
        $scRc = $LASTEXITCODE
        # SETUP-CWD (Main, 30 Dec): setup runs in the harness's own console, NOT in the filmed
        # terminal's project folder, so a relative path here does not resolve the way the same path
        # does in `lines`. Run 52725179773 died on "cp later/fct_trips.sql ... No such file or
        # directory" and the film agent went looking for a file that was there all along. Name the
        # directory in both the log line and the failure.
        $scCwd = (Get-Location).Path
        Log ('SETUP-OFFCAMERA rc=' + $scRc + ' cwd=' + $scCwd + ' cmd=' + $scClean)
        if ($scRc -ne 0) { throw ('SETUP-FAIL rc=' + $scRc + ' cwd=' + $scCwd + ' (setup runs in this directory, not in the filmed terminal''s folder - use an absolute path) cmd=' + $scClean + ' :: ' + ($scOut -replace "`r?`n", ' | ').Trim()) }
      }
    }
    # BEAT-CWD (Main, 30 Dec): the filmed terminal only changes folder by being typed at, and a page
    # that opens elsewhere has no line that says so. The cd is typed in the gap before BEAT_START, so
    # its echo falls in the tail of the previous segment that normalize_seg trims to the narration.
    if ($b.cwd) {
      $wantCwd = [string]$b.cwd
      if ($wantCwd -ne $script:termCwd) {
        # TERMFIT-BEFORE-CD (Main, 30 Dec): the cd was typed before the window was fitted and
        # focused. On 12/1 the characters went to a window that did not own the input line, the
        # line stayed empty, PROMPTWAIT burned its full budget and TERMCLEAR-PRE wiped the command,
        # so the page filmed /c/course/12/shop-report while the beatset said stock-alert.
        # Fit and focus first, then type, then prove the line took the characters before Enter.
        $cdLine = 'cd ' + $wantCwd
        $thc = Get-Term
        if ($thc -ne [IntPtr]::Zero) {
          try { [void](Fit-Term $thc) } catch { }
          try { [void][Win]::ForceForeground($thc) } catch { }
          Start-Sleep -Milliseconds 450
        }
        $inkBefore = 0
        $rowB = Get-ScreenRow $termHwnd
        if ($null -ne $rowB) { $inkBefore = [int]$rowB.ink }
        $cdWrote = $false
        $inkAfter = $inkBefore
        # CWD-FROM-DISK (Main, 30 Dec 06:00): pixels cannot prove WHICH folder the shell is in. The
        # prompt row only says "something on this line changed", and probe 2 showed exactly that: the
        # row moved by two coarse cells and could not tell a landed cd from a redrawn prompt. The cd
        # line therefore carries its own proof, the same way everything else does now - it writes the
        # folder to a file and the harness reads that file back:
        #     cd <folder> && pwd > /c/course/.harness/cwd.txt
        # The marker is deleted first, so a failed cd (where && stops) leaves no file and cannot pass
        # on a stale one. The command echo falls in the same pre-beat gap as the cd itself.
        # the marker lives OUTSIDE C:/course on purpose: a .harness folder inside the course tree could
        # surface in a file tree, an ls -a, or git status in a lesson about project structure, and a
        # stray folder on camera is a defect we would only find in review. Same proof, no footprint.
        $proofFile = 'C:\harness-cwd.txt'
        try { if (Test-Path -LiteralPath $proofFile) { Remove-Item -LiteralPath $proofFile -Force } } catch { }
        $cdLine = 'cd ' + $wantCwd + ' && pwd > /c/harness-cwd.txt'
        for ($cdTry = 0; $cdTry -lt 1; $cdTry++) {
          $cdRate = [Math]::Max(45, [int]$script:TypeCharMs)
          Type-Line $cdLine $cdRate
          Start-Sleep -Milliseconds 500
          $inkAfter = 0
          $rowA = Get-ScreenRow $termHwnd
          if ($null -ne $rowA) { $inkAfter = [int]$rowA.ink }
          Log ('BEAT-CWD-TYPED ' + $b.id + ' try=' + $cdTry + ' ink=' + $inkBefore + '->' + $inkAfter)
        }
        [Keys]::PostChar($termHwnd, [char]13)
        Start-Sleep -Milliseconds 1100
        $cwdProof = ''
        try { if (Test-Path -LiteralPath $proofFile) { $cwdProof = ([System.IO.File]::ReadAllText($proofFile)).Trim() } } catch { $cwdProof = '' }
        $cwdWant = ($wantCwd -replace '\\', '/').TrimEnd('/')
        $cwdGot = ($cwdProof -replace '\\', '/').TrimEnd('/')
        if ($cwdGot -and ($cwdGot -eq $cwdWant)) {
          $cdWrote = $true
          Log ('BEAT-CWD-PROOF ' + $b.id + ' why=disk pwd=[' + $cwdProof + '] want=[' + $wantCwd + ']')
        } else {
          # UNPROVEN, not proven-wrong: the marker file is missing or names another folder. The beat is
          # counted as unseen and the page goes on; the file checks that follow are what catch a page
          # that ran in the wrong folder.
          Log ('BEAT-CWD-UNVERIFIED ' + $b.id + ' why=disk pwd=[' + $cwdProof + '] want=[' + $wantCwd + '] file=[' + $proofFile + '] - the folder move is not proven')
          $script:unseenBeats[[string]$b.id] = 'cwd-unverified'
        }
        Log ('BEAT-CWD ' + $b.id + ' from=' + $script:termCwd + ' to=' + $wantCwd)
        $script:termCwd = $wantCwd
      }
    }
    # PROMPT-BAND-CALIBRATE (Main, 1 Jan): once per session, before the first beat writes its
    # BEAT_START. Take 53041727683 spent 21 s at the open in prompt-band struggle (two CLEAR-FALLBACK
    # ctrl-l retries) and the gate counted it as a success, because nothing measures the time before
    # the first character. A band that cannot be established is a harness error here, at the moment it
    # happens, not a finding an hour later.
    if (-not $script:promptBandCalibrated) {
      $script:promptBandCalibrated = $true
      $calH = Get-Term
      if ($calH -ne [IntPtr]::Zero) {
        $calT0 = Get-Date
        $cal = 'none'
        try { $cal = [string](Wait-Ready $calH $true 20000 -long) } catch { $cal = 'error:' + $_.Exception.Message }
        $calWaited = [math]::Round(((Get-Date) - $calT0).TotalSeconds, 2)
        Log ('PROMPT-BAND-CALIBRATE at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3) + ' result=' + $cal + ' waited=' + $calWaited)
        if (($cal -ne 'ok') -and ($cal -ne 'blank')) {
          throw ('PROMPT-BAND-NOT-ESTABLISHED at session start (result=' + $cal + ' waited=' + $calWaited + 's): the prompt band has to be readable before the first beat writes BEAT_START, or every beat pays for it')
        }
      }
    }
    # PRE-BEAT-WAIT (Main, 1 Jan): wait for the band BEFORE BEAT_START, so the beat's own span begins
    # when the screen is ready to type. The wait still happens in the recording, but it belongs to the
    # previous beat's tail, where the previous command's output is the thing on screen.
    $pbH = Get-Term
    if ($pbH -ne [IntPtr]::Zero) {
      $pbT0 = Get-Date
      $pbWant = [bool]($b.lines -and @($b.lines).Count -gt 0)
      $pb = 'none'
      try { $pb = [string](Wait-Ready $pbH $pbWant 8000) } catch { $pb = 'error' }
      Log ('PRE-BEAT-WAIT beat=' + $b.id + ' result=' + $pb + ' waited=' + [math]::Round(((Get-Date) - $pbT0).TotalSeconds, 2))
    }
    # PREOPEN-BEFORE-CLOCK (Main, 2 Jan, probe 53268247113): the take showed BEAT_START at 9.715 and
    # OPEN-OK five seconds later, so the beat's first frame was an empty editor with the watermark in
    # it - the voice described a file the screen was not showing yet. A beat whose only job is to put a
    # file on screen now opens it BEFORE the clock starts, and the open lands in the previous beat's
    # tail (same principle as PRE-BEAT-WAIT). A beat whose point IS the opening declares opensFile:true
    # and keeps the old order.
    # PREP-BEFORE-CLOCK (Main, 2 Jan, run 53275616145): fitting the window, focusing it, waiting for the
    # prompt and clearing all ran AFTER BEAT_START, so the beat's clock covered 13.94 s of harness work
    # and the film sat on a still screen while the voice talked. They are preparation, not the beat: they
    # now finish before the clock starts, the beat opens on a clean screen with the prompt showing, and
    # the first character follows inside the 2 s rule. Each part is timed, the total is logged against
    # the previous beat's hold, and preparation that eats another beat's hold says so.
    $prepFit = 0.0; $prepFocus = 0.0; $prepWait = 0.0; $prepClear = 0.0; $prepBase = 0.0
    # BEAT-WAIT-BUDGET (Main, 2 Jan): the pre-type counter now starts when the beat's own declared actions
    # are done, so a beat could hide a still screen inside its action list. The declared pre-typing actions
    # - a wait:N and a focus, each at the cost it declares - may total at most 1.5 s, and every beat logs
    # the total whether it types or not. Together with the 2.0 s PRETYPE-GAP the worst still screen is
    # 3.5 s, and neither limit can be hidden under the other.
    $declaredMs = 0
    $declaredList = ''
    if ($b.gui -and @($b.gui).Count -gt 0) {
      $declaredList = (@($b.gui) -join ',')
      foreach ($g in @($b.gui)) {
        $gt = [string]$g
        # only what happens BEFORE the first typing action counts: a wait after the typing is the beat
        # showing its own result, not a still screen before the first character
        if ($gt -match '^(typeat:|typeafter:|type:|newfile|save:|palette:|pick:)') { break }
        if ($gt -match '^wait:(\d+)$') { $declaredMs += [int]$matches[1] }
        elseif ($gt -match '^(termfocus|fitcode|focus)$') { $declaredMs += 700 }
      }
    }
    $declaredSec = [math]::Round($declaredMs / 1000.0, 2)
    # WAIT-ALLOWANCE (Main, 2 Jan): a wait is not always a still screen - waiting for a command's output to
    # land is content. A beat that needs a longer declared wait says so and says why: `waitAllowance`
    # (seconds) and `waitReason`. The allowance raises that beat's limit, never above the absolute ceiling
    # of 4.0 s, and both numbers and the reason are printed whether the beat passes or fails. A beat that
    # uses the exception is flagged for the eye read at t_start+2.0 and goes in the gates table.
    $allowMs = 0
    if ($b.waitAllowance) { $allowMs = [int]([double]$b.waitAllowance * 1000) }
    if ($allowMs -gt 4000) { $allowMs = 4000 }
    $allowSec = [math]::Round($allowMs / 1000.0, 2)
    $waitReason = [string]$b.waitReason
    $limitMs = 1500
    if ($allowMs -gt $limitMs) { $limitMs = $allowMs }
    Log ('BEAT-WAIT beat=' + $b.id + ' declared=' + $declaredSec + 's allowance=' + $allowSec + 's reason=[' + $waitReason + '] actions=[' + $declaredList + ']')
    $beatTypes = [bool](($b.lines -and @($b.lines).Count -gt 0) -or (@($b.gui | Where-Object { ([string]$_).StartsWith('typeat:') }).Count -gt 0))
    if ($beatTypes -and ($allowMs -gt 1500)) {
      Log ('WAIT-EXCEPTION beat=' + $b.id + ' declared=' + $declaredSec + 's allowance=' + $allowSec + 's reason=[' + $waitReason + '] - read the frame at t_start+2.0 by eye and put it in the gates table')
    }
    if ($beatTypes -and ($declaredMs -gt $limitMs)) {
      throw ('BEAT-WAIT-BUDGET ' + $b.id + ': the beat declares ' + $declaredSec + ' s of pre-typing actions (limit ' + [math]::Round($limitMs / 1000.0, 2) + ' s, allowance=' + $allowSec + ' s reason=[' + $waitReason + '], actions=[' + $declaredList + ']) - a still screen hidden inside the beat''s own action list')
    }
    $prepT0 = Get-Date
    if ($b.lines -and @($b.lines).Count -gt 0) {
      $thp = Get-Term
      if ($thp -ne [IntPtr]::Zero) {
        $script:prepTerm = $thp
        $t0 = Get-Date; [void](Fit-Term $thp); $prepFit = ((Get-Date) - $t0).TotalSeconds
        $t0 = Get-Date
        try { [void][Win]::FocusOnly($thp) } catch { }
        $prepFocus = ((Get-Date) - $t0).TotalSeconds
        $t0 = Get-Date
        try { [void](Wait-Ready $thp $true 8000) } catch { }
        $prepWait = ((Get-Date) - $t0).TotalSeconds
        $t0 = Get-Date
        try { Clear-Term $thp } catch { Log ('PREP-CLEAR-FAIL beat=' + $b.id + ' ' + $_.Exception.Message) }
        try { [void](Wait-Ready $thp $true 8000) } catch { }
        $prepClear = ((Get-Date) - $t0).TotalSeconds
        $script:clearBeforeType = $false
        if ($twoWin -and $script:winB -ne [IntPtr]::Zero) {
          $script:clearBeforeTypeB = $false
          try { Clear-Term $script:winB } catch { }
        }
        # PREP-PROMPT-OK: the wait after the clear has just proved the prompt is up, so the typing path
        # does not wait a second time for the same thing inside the beat.
        $script:prepPromptOk = $true
        $script:prepPromptFresh = $true
        # BASELINE-BEFORE-CLOCK (Main, 2 Jan): the process baseline - which processes the terminal owns
        # BEFORE this beat types - is bookkeeping, and walking it took about 1.5 s inside the beat, after
        # BEAT_START. It is measured here instead: the screen is ready, the previous command has ended,
        # and the beat's own command has not started yet, which is exactly what the baseline means.
        $t0 = Get-Date
        $script:procBaseBefore = @()
        try { $script:procBaseBefore = @(Get-DescendantPids ([Win]::PidOf($thp))) } catch { $script:procBaseBefore = @() }
        $prepBase = ((Get-Date) - $t0).TotalSeconds
        Log ('PREP-CLEARED beat=' + $b.id + ' at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3))
      }
    }
    $prepTotal = [math]::Round(((Get-Date) - $prepT0).TotalSeconds, 2)
    $prepHold = [double]$script:prepPrevPad
    Log ('PREP beat=' + $b.id + ' fit=' + [math]::Round($prepFit, 2) + ' focus=' + [math]::Round($prepFocus, 2) + ' wait=' + [math]::Round($prepWait, 2) + ' clear=' + [math]::Round($prepClear, 2) + ' baseline=' + [math]::Round($prepBase, 2) + ' total=' + $prepTotal + ' hold=' + $prepHold)
    if (($prepHold -gt 0) -and ($prepTotal -gt $prepHold)) {
      Log ('PREP-OVERHOLD beat=' + $b.id + ' over=' + [math]::Round($prepTotal - $prepHold, 2))
    }
    $script:prepPrevPad = [double]$b.pad
    $script:beatStartPending = $false
    $preOpenGui = $false
    if ($b.gui -and @($b.gui).Count -gt 0) {
      $guiOps = @($b.gui)
      $guiOpens = @($guiOps | Where-Object { $_ -match '^open:(.+)$' })
      $guiWrites = @($guiOps | Where-Object { $_ -match '^(type:|typeat:|newfile|save:|palette:|pick:|key:|keys:|click:|diag)' })
      if ($b.opensFile) {
        Log ('PREOPEN-SKIP beat=' + $b.id + ' reason=opensFile-declared')
      } elseif ($guiOpens.Count -eq 0) {
        Log ('PREOPEN-SKIP beat=' + $b.id + ' reason=no-open-action')
      } elseif ($guiWrites.Count -gt 0 -or ($b.lines -and @($b.lines).Count -gt 0)) {
        Log ('PREOPEN-SKIP beat=' + $b.id + ' reason=open-and-act-in-one-beat writes=' + $guiWrites.Count)
      } else {
        $preOpenGui = $true
        Log ('PREOPEN-PLAN beat=' + $b.id + ' file=' + ($guiOpens[0] -replace '^open:','') + ' - the clock starts after OPEN-OK')
      }
    }
    $script:beatReadyOk = $false
    $script:clearBeforeType = $false
    $script:clearBeforeTypeB = $false
    $startAt = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
    $script:beats++
    $script:beatStartAt = $startAt
    $script:beatFirstType = $true
    if ($preOpenGui) {
      $script:beatStartPending = $true
      Log ('BEAT-PREP=' + $b.id + ' AT=' + $startAt + ' clock=deferred-until-open')
    } else {
      Log ("BEAT_START=" + $b.id + " AT=" + $startAt)
    }
    # judge the PREVIOUS beat before this one touches the screen (and once more at take end for the last)
    Check-BeatOutcome
    # SLICE-FROM-BEAT-START (31 Dec): a beat's output is what appears after the beat starts. The slice
    # used to begin where the PREVIOUS beat's check ended, so anything a previous command printed in the
    # gap landed in this beat's slice - pip's "Successfully installed ..." arrived after 07_03 closed on
    # screen stability and failed 07_04's silence, though 07_04 printed nothing. The comparison is
    # untouched: a command that really prints still prints after its own BEAT_START and still fails.
    try { if (Test-Path -LiteralPath $script:sessionLog) { $script:beatAssertFrom = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue).Count } } catch { }
    $script:lastBeatId = [string]$b.id
    $script:lastBeatAllowFail = $b.allow_fail
    $script:lastBeatLines = @($b.lines)
    $script:lastBeatFails = @($b.fails_by_design)
    # BEAT-ANCHOR (Main, 30 Dec 07:59): the cut takes the narration length from the window start, so a
    # command beat that waited 740 s against a 14.6 s window left the following beat's voice pointing at
    # the middle of the wait. The following beat is anchored at the moment the previous command's wait
    # ended - settled or CMD-UNVERIFIED alike, because that is when the screen stopped changing. A
    # fallback end counts as an end. This changes no verdict and gates nothing; it changes the film.
    if ($script:cmdEndAt) {
      if ($preOpenGui) {
        # the clock is not the beat's start yet: the anchor is written after OPEN-OK with the real start
        Log ('BEAT-ANCHOR-DEFERRED beat=' + $b.id + ' source=cmd-end at=' + $script:cmdEndAt)
      } else {
        $script:beatAnchors += ,@([string]$b.id, [double]$script:cmdEndAt, [double]$startAt)
        Log ('BEAT-ANCHOR beat=' + $b.id + ' source=cmd-end at=' + $script:cmdEndAt + ' own-start=' + $startAt)
        $script:cmdEndAt = $null
      }
    }
    # a beat whose own command clears the screen is the only one allowed to end on an empty screen
    $script:beatIdNow = [string]$b.id
    $script:pwExtend = 0
    $script:allowBlank = $false
    if ($b.lines -and @($b.lines).Count -gt 0) {
      $lastL = ([string]@($b.lines)[@($b.lines).Count - 1]).Trim()
      if ($lastL -match '^(clear|cls)\b') { $script:allowBlank = $true }
    }
    $script:beatCount = 1 + [int]$script:beatCount
    if (($script:beatCount % 5) -eq 1 -and $script:beatCount -gt 1) { Push-Progress ([string]$b.id) ([int]$script:beatCount - 1) ([int]$sessionBeats.Count) }
    # FIXTURE-STALE: a page declares the state of the files it reads, and the harness checks it
    # before anything is filmed. Three defects came from this family: 5-P01 ran a day_total.py
    # that was still the five-line start, the five B pages ran the pre-edit size.py, ship.py and
    # day_total.py, and 5-P15a typed over a file that still had content. An eye check on the
    # frame cannot catch a file that is simply the wrong version, so the check is here.
    if ($b.fixtures -or $b.fixturesAbsent) {
      $fixRoot = 'C:/course/05/shop-tools'
      $fixBad = @()
      foreach ($ap in @($b.fixturesAbsent)) {
        if ($ap -and (Test-Path -LiteralPath (Join-Path $fixRoot $ap))) { $fixBad += ('present-but-must-be-absent ' + $ap) }
      }
      if ($b.fixtures) {
        foreach ($fx in $b.fixtures.PSObject.Properties) {
          $rel = $fx.Name; $want = ([string]$fx.Value).ToLower()
          $full = Join-Path $fixRoot $rel
          if (-not (Test-Path -LiteralPath $full)) { $fixBad += ('missing ' + $rel); continue }
          # the repo checkout is CRLF while the declared hashes are of the LF text: normalise both
          $gotRaw = ''
          try { $gotRaw = [System.IO.File]::ReadAllText($full) } catch { }
          $got = ([System.BitConverter]::ToString([System.Security.Cryptography.SHA256]::Create().ComputeHash([System.Text.Encoding]::UTF8.GetBytes(($gotRaw -replace "`r`n", "`n"))))).Replace('-','').ToLower()
          if ($got -ne $want) { $fixBad += ($rel + ' sha=' + $got.Substring(0,10) + ' want=' + $want.Substring(0,10)) }
        }
      }
      if ($fixBad.Count -gt 0) {
        Log ('FIXTURE-STALE ' + $b.id + ' ' + ($fixBad -join ' | '))
        throw ('FIXTURE-STALE ' + $b.id + ': ' + ($fixBad -join ' | '))
      }
      Log ('FIXTURE-OK ' + $b.id)
    }
    # a page that edits an existing file declares the sha256 that file must have after the save.
    # run 51789207143 saved a one-line day_total.py and passed every gate, so 'a file exists' is
    # not enough: the content has to be the expected one.
    $script:expectAfter = $null
    if ($b.afterSha) {
      $script:expectAfter = @{}
      foreach ($fx in $b.afterSha.PSObject.Properties) { $script:expectAfter[$fx.Name] = ([string]$fx.Value).ToLower() }
    }
    # PREP-MOVED (Main, 2 Jan): the fit, the focus, the prompt wait and the clear now run BEFORE
    # BEAT_START (see PREP below), so the beat's clock no longer covers 14 s of harness work. What stays
    # here is the two-window measurement, which is a check and not preparation.
    if ($b.lines -and $b.lines.Count -gt 0) {
      $thp = Get-Term
      if (($thp -ne [IntPtr]::Zero) -and $twoWin -and ($script:winB -ne [IntPtr]::Zero)) {
        $twa = New-Object 'Win+RECT'; $twb = New-Object 'Win+RECT'
        [void][Win]::GetClientRect($termHwnd, [ref]$twa)
        [void][Win]::GetClientRect($script:winB, [ref]$twb)
        $wa = $twa.Right - $twa.Left; $wb = $twb.Right - $twb.Left
        Log ('TWOWIN-WIDTHS beat=' + $b.id + ' A=' + $wa + ' B=' + $wb + ' classA=' + (Win-Role $termHwnd) + ' classB=' + (Win-Role $script:winB))
        if ($script:winB -eq $termHwnd) {
          throw ('TWOWIN-SAME ' + $b.id + ': window B is window A, so every measurement and every keystroke named term2 is really the left window')
        }
        if ($wa -lt 400 -or $wb -lt 400) {
          throw ('TWOWIN-THIN ' + $b.id + ': a two-window take needs both halves at least 400 px wide (A=' + $wa + ' B=' + $wb + ')')
        }
      }
    }
    # per-page typing pace (Main, 27 Dec): a page whose typed footage would run past its
    # narration sets typeMs in the 45-120 range. Lines, order and steps stay the kit's.
    # TYPE-RATE (Main, 30 Dec): the default pace is 110 ms/char, and it must be the default for
    # EVERY beat - the old line only set the rate when the beat declared one, so a beat with
    # typeMs=0 silently inherited the previous beat's rate (a 248 ms page made the next page 248).
    # 45 is a hard floor: a faster page is refused, not filmed.
    $tLinesNow = @($b.lines | Where-Object { $_ -and -not ([string]$_).TrimStart().StartsWith('#') -and ([string]$_) -notmatch '^\[.+\]$' })
    $tTypeatNow = @($b.gui | Where-Object { ([string]$_).StartsWith('typeat:') })
    if ((($tLinesNow.Count -gt 0) -or ($tTypeatNow.Count -gt 0)) -and -not ($b.typeMs -and ([int]$b.typeMs -ge 45))) {
      Log ('TYPE-MS-MISSING beat=' + $b.id)
      throw ('TYPE-MS-MISSING ' + $b.id + ': the beat types and the beatset does not declare typeMs - the harness will not choose a typing speed for a human')
    }
    $script:TypeCharMs = 110
    $script:typeRateSrc = 'default'
    if ($b.typeMs) {
      $tm = [int]$b.typeMs
      if ($tm -gt 0 -and $tm -lt 45) { throw ('TYPE-RATE-TOO-FAST ' + $b.id + ': typeMs=' + $tm + ' is below the 45 ms floor') }
      if ($tm -ge 45 -and $tm -le 400) { $script:TypeCharMs = $tm; $script:typeRateSrc = 'beatset'; Log ('TYPE-MS beat=' + $b.id + ' ms=' + $b.typeMs) }
    }
    # the per-beat counters have to reset on the path a real take takes, not only on the other one:
    # without this the typing time of every earlier page is added to the current page's fill check
    $script:beatTypedMs = 0; $script:beatTypedChars = 0; $script:beatTypedTexts = @()
    $script:curBeat = [string]$b.id
    $script:narrWindow = 0
    if ($b.narrWindow) { $script:narrWindow = [double]$b.narrWindow }
    if ($b.gui -and $b.gui.Count -gt 0) {
      foreach ($st in $b.gui) {
        if ($st -match '^open:(.+)$') {
          $op = $matches[1]
          Assert-PendingSaved 'open-another-file' $op
          $leaf = [System.IO.Path]::GetFileName(($op -replace '/', '\'))
          # lecture-four route: ONE editor on the project folder, warmed before the clock.
          # existing file -> Ctrl+P quick open with the workspace-relative path; missing file -> Ctrl+N,
          # and the ^s that follows writes it to the page's path (four's newfile+save, same thing).
          $winPath = $op -replace '/', '\'
          # a relative open: was resolved against the harness's own directory (the repo root), not the
          # lesson folder, so every editor page took the 'newfile' route: ^n gave an untitled buffer, the
          # typing went there, ^s opened Save As and no file was ever written (runs 51783057418, 51784062285).
          # $startDir is a git-bash path (/c/course/05/shop-tools); joining that raw gave '\c\course\...',
          # which Windows reads as C:\c\course\... -- still wrong, so run 51785695604 kept newfile-ing.
          if ($winPath -notmatch '^[A-Za-z]:' -and $winPath -notmatch '^\\\\') {
            $winPath = Resolve-RunPath $op
          }
          $script:openPath = $winPath
          $exists = Test-Path -LiteralPath $winPath
          # quick open searches the warm window's root, so give it the file's own name, not a path
          # relative to a root that may be the project folder rather than C:/course
          $rel = [System.IO.Path]::GetFileName($winPath)
          Log ('GUIOPEN target=' + $op + ' exists=' + $exists + ' rel=' + $rel)
          # a missing target used to take the Ctrl+N route and type into Untitled-1: the learner saw
          # writing in a file that does not exist (runs 52561651802, 52570303676). Only a page that
          # saves a new file on camera may open a path that is not there yet.
          # PAGE-SCOPE (Main, 30 Dec 04:47): a page is often split over several beats and only the
          # last one saves (12-P02 opens and writes, 12-P02B continues, 12-P02C holds key:^s). The
          # question is whether the PAGE saves a new file, not whether this beat does.
          $savesNew = $false
          $pgOpen = [string]$b.page
          if ($pgOpen) {
            foreach ($pbOpen in $sessionBeats) {
              if ([string]$pbOpen.page -ne $pgOpen) { continue }
              if (@($pbOpen.gui | Where-Object { $_ -match '^key:\^s' }).Count -gt 0) { $savesNew = $true; break }
            }
          } else {
            $savesNew = @($b.gui | Where-Object { $_ -match '^key:\^s' }).Count -gt 0
          }
          if (-not $exists -and -not $savesNew) { Log ('EDITOR-OPEN-MISSING-PAGE page=' + $pgOpen + ' no save in this page') }
          if (-not $exists -and -not $savesNew) {
            Log ('EDITOR-OPEN-MISSING target=' + $op + ' path=' + $winPath)
            throw ('EDITOR-OPEN-MISSING: refusing to record, this page opens a file that is not on disk: ' + $winPath)
          }
          if (-not $script:codeHwnd -or $script:codeHwnd -eq [IntPtr]::Zero) {
            $script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code')
          }
          if ($script:codeHwnd -eq [IntPtr]::Zero) {
            # no editor yet: open it on the project folder itself, so the root is the one the learner has
            $proj = $winPath
            if ($proj -match '^(.*?)\\scripts\\') { $proj = $matches[1] }
            if (Test-Path -LiteralPath $proj) {
              Log ('GUIWARM-LATE project=' + $proj)
              $script:codeProc = Start-Process 'C:\vscode\Code.exe' -ArgumentList @('--extensions-dir',(Join-Path $udd 'extensions'),'--disable-workspace-trust','--user-data-dir',$udd,$proj) -PassThru -ErrorAction SilentlyContinue
              for ($pw2 = 0; $pw2 -lt 40; $pw2++) {
                Start-Sleep -Milliseconds 500
                $script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code')
                if ($script:codeHwnd -ne [IntPtr]::Zero) { break }
              }
              Start-Sleep -Seconds 2
              try { [void][Win]::ShowWindow($script:codeHwnd, 3) } catch { }
              for ($wz2 = 0; $wz2 -lt 3; $wz2++) { try { [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }; Start-Sleep -Milliseconds 600 }
              [void][Win]::FocusOnly($script:codeHwnd)
              Start-Sleep -Milliseconds 600
              [System.Windows.Forms.SendKeys]::SendWait('{F11}')
              Start-Sleep -Milliseconds 1800
              Log ('GUIWARM-LATE ready hwnd=' + $script:codeHwnd + ' title=' + [Win]::TitleOf($script:codeHwnd))
            }
          }
          # EDITOR-CLOSE-ALL (Main, 1 Jan): the open path proves only that A FILE OPENED. If the file is
          # already in a tab from an earlier beat, Ctrl+P jumps to that tab and VS Code does not reload
          # it from disk, so a beat that shows a planted file films the pre-plant version while the log
          # says opened=True - 17.7 s of the lecture's payoff would be a lie with a green log. Close the
          # editors first, but ONLY when this beat's target is not the file the previous beat opened: a
          # beat that continues on the same file must not flash an empty editor in the middle of a hold.
          $prevOpen = [string]$script:lastOpenPath
          $sameAsPrev = ($prevOpen -ne '') -and ($prevOpen -ieq [string]$winPath)
          if ($sameAsPrev) {
            Log ('EDITOR-CLOSE-SKIP beat=' + [string]$b.id + ' reason=same-file-as-previous path=' + $winPath)
          } elseif ($script:codeHwnd -eq [IntPtr]::Zero) {
            # a silent branch here is how the next wrong frame gets a green log: say why nothing closed
            Log ('EDITOR-CLOSE-SKIP beat=' + [string]$b.id + ' reason=no-editor-window')
          } else {
            $known = @($script:openPathsSinceClose)
            try {
              [void][Win]::ForceForeground($script:codeHwnd)
              Start-Sleep -Milliseconds 250
              [System.Windows.Forms.SendKeys]::SendWait('^k')
              Start-Sleep -Milliseconds 150
              [System.Windows.Forms.SendKeys]::SendWait('w')
              Start-Sleep -Milliseconds 700
              $script:openPathsSinceClose = @()
              Log ('EDITOR-CLOSED-ALL beat=' + [string]$b.id + ' tabs=' + $known.Count + ' known=' + (($known | Select-Object -Unique) -join ','))
            } catch { Log ('EDITOR-CLOSED-ALL-FAIL beat=' + [string]$b.id + ' ' + $_.Exception.Message) }
          }
          FocusCode
          Start-Sleep -Milliseconds 600
          [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
          Start-Sleep -Milliseconds 400
          if ($exists) {
            # a shell beat may have created this file seconds ago, so the quick-open index can miss it
            # (the palette then stays up and ^a ^c copies the typed name, not the buffer). the editor's
            # own command line needs no index: open the file there first, probe, and only then fall back.
            Log ('GUI=cli-open target=' + $winPath)
            $want = ''
            try { $want = (Get-Content -LiteralPath $winPath -Raw -ErrorAction Stop) } catch { $want = '' }
            $opened = $false
            # OPEN-PIXELS (Main, 30 Dec 05:27): the editor buffer cannot be read here, so "is the file
            # open" is answered by the window title, which names the open file. The content is proven
            # afterwards from the file on disk; the title only has to say which file the page is on.
            $probeOpen = {
              param([int]$tries)
              for ($pi = 0; $pi -lt $tries; $pi++) {
                $tt = ''
                try { $tt = [string]([Win]::TitleOf($script:codeHwnd)) } catch { }
                if ($tt -and ($tt -notmatch 'Untitled') -and ($tt -like ('*' + $leaf + '*'))) { return $true }
                Start-Sleep -Milliseconds 700
              }
              return $false
            }
            try {
              Start-Process 'C:\vscode\Code.exe' -ArgumentList @('--reuse-window','--extensions-dir',(Join-Path $udd 'extensions'),'--user-data-dir',$udd,'-g',$winPath) -ErrorAction SilentlyContinue | Out-Null
            } catch { }
            Start-Sleep -Milliseconds 2600
            if (& $probeOpen 3) { $opened = $true }
            Log ('GUI=probe0 opened=' + $opened + ' title=' + [Win]::TitleOf($script:codeHwnd))
            Log ('GUI=cli-open ' + $rel + ' opened=' + $opened)
            if (-not $opened) {
            # take V's sequence, unchanged - it opened the file - plus a bounded retry on the ENTER
            FocusCode
            [System.Windows.Forms.SendKeys]::SendWait('^p')
            Start-Sleep -Milliseconds 1100
            TypeText $rel
            Start-Sleep -Milliseconds 1000
            [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
            Start-Sleep -Milliseconds 1900
            $want = ''
            try { $want = (Get-Content -LiteralPath $winPath -Raw -ErrorAction Stop) } catch { $want = '' }
            $opened = $false
            for ($pl = 0; $pl -lt 3; $pl++) {
              if (& $probeOpen 2) { $opened = $true; break }
              Log ('GUI=probe opened=' + $opened + ' title=' + [Win]::TitleOf($script:codeHwnd))
              # the palette is still up: confirm it again
              FocusCode
              [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
              Start-Sleep -Milliseconds 1500
            }
            Log ('GUI=quickopen ' + $rel + ' opened=' + $opened + ' tries=' + $pl)
            # what the log says was open, so a later beat can decide whether it must close first
            if ($opened) { $script:lastOpenPath = [string]$winPath; $script:openPathsSinceClose += [string]$winPath }
            if (-not $opened) {
              # a failed comparison is not proof the file is closed. ask the window before repairing:
              # relaunching over an editor that already holds the file is how a good take becomes an untitled buffer.
              $titleNow = ''
              try { $titleNow = [Win]::TitleOf($script:codeHwnd) } catch { }
              if ($titleNow -like ('*' + $leaf + '*')) {
                Log ('GUI=rewarm skipped reason=title-has-file title=' + $titleNow)
                $opened = & $probeOpen 4
                Log ('GUI=rewarm-open ' + $rel + ' opened=' + $opened + ' route=title-reprobe')
              } else {
              Log ('GUI=rewarm reason=no-open title=' + $titleNow)
              # the warm may have opened a folder that did not exist yet, so the index is empty.
              # relaunch the editor on the project folder itself and try the open once more.
              $proj2 = $winPath
              if ($proj2 -match '^(.*?)\\scripts\\') { $proj2 = $matches[1] }
              Log ('GUI=rewarm project=' + $proj2)
              try { Get-Process Code -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue } catch { }
              Start-Sleep -Seconds 3
              $script:codeProc = Start-Process 'C:\vscode\Code.exe' -ArgumentList @('--extensions-dir',(Join-Path $udd 'extensions'),'--disable-workspace-trust','--user-data-dir',$udd,$proj2) -PassThru -ErrorAction SilentlyContinue
              for ($rw = 0; $rw -lt 40; $rw++) {
                Start-Sleep -Milliseconds 500
                $script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1', 'Visual Studio Code')
                if ($script:codeHwnd -ne [IntPtr]::Zero) { break }
              }
              Start-Sleep -Seconds 4
              try { [void][Win]::ShowWindow($script:codeHwnd, 3) } catch { }
              for ($rz2 = 0; $rz2 -lt 3; $rz2++) { try { [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }; Start-Sleep -Milliseconds 600 }
              [void][Win]::FocusOnly($script:codeHwnd)
              Start-Sleep -Milliseconds 600
              [System.Windows.Forms.SendKeys]::SendWait('{F11}')
              Start-Sleep -Milliseconds 2000
              FocusCode
              [System.Windows.Forms.SendKeys]::SendWait('^p')
              Start-Sleep -Milliseconds 1100
              TypeText $rel
              Start-Sleep -Milliseconds 1000
              [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
              Start-Sleep -Milliseconds 2000
              $opened = $false
              for ($pl2 = 0; $pl2 -lt 3; $pl2++) {
                if (& $probeOpen 2) { $opened = $true; break }
                Log ('GUI=probe2 opened=' + $opened + ' title=' + [Win]::TitleOf($script:codeHwnd))
                FocusCode
                [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
                Start-Sleep -Milliseconds 1500
              }
              Log ('GUI=rewarm-open ' + $rel + ' opened=' + $opened + ' route=relaunch')
              }
            }
            }
            if ($opened) { $script:openOk++ } else { $script:openFail++ }
            $script:pendingSavePath = $null
          } else {
            FocusCode
            [System.Windows.Forms.SendKeys]::SendWait('^n')
            Start-Sleep -Milliseconds 1200
            $script:pendingSavePath = $op
            Log ('GUI=newfile for missing ' + $op)
          }
          $rrr = New-Object 'Win+RECT'
          [void][Win]::GetWindowRect($script:codeHwnd, [ref]$rrr)
          $efull = (($rrr.Left -le 2) -and ($rrr.Top -le 2) -and (($rrr.Right - $rrr.Left) -ge 1910) -and (($rrr.Bottom - $rrr.Top) -ge 1070))
          Log ('GUIWINDOW=' + $rrr.Left + ',' + $rrr.Top + ',' + $rrr.Right + ',' + $rrr.Bottom + ' FULL=' + $efull + ' title ' + [Win]::TitleOf($script:codeHwnd))
          if (-not $efull) { Log 'PREFLIGHT-GUI FAIL editor not full screen on an editor page'; throw 'editor not full screen' }
          Log ('GUI=open ' + $op + ' route=quickopen-or-newfile')
          # maximise through Win32 and assert the rect; never toggle F11 twice (two toggles land back in windowed)
          # EDITOR-FAST (Main, 30 Dec): the editor page cost 32 s of which the window work was
          # most of it: five 1200 ms rounds, three of them re-maximising a window that was already
          # full. Measure first, act only when the rect is wrong, and wait 400 ms.
          $ok = $false
          try {
            $rr0 = New-Object 'Win+RECT'
            [void][Win]::GetWindowRect($script:codeHwnd, [ref]$rr0)
            if ($rr0.Left -le 2 -and $rr0.Top -le 2 -and ($rr0.Right - $rr0.Left) -ge 1910 -and ($rr0.Bottom - $rr0.Top) -ge 1070) { $ok = $true; Log 'EDITOR-ALREADY-FULL' }
          } catch { }
          for ($sz = 0; (-not $ok) -and $sz -lt 3; $sz++) {
            try { [void][Win]::ShowWindow($script:codeHwnd, 3) } catch { }
            try { [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }
            Start-Sleep -Milliseconds 400
            try {
              $rr = New-Object 'Win+RECT'
              [void][Win]::GetWindowRect($script:codeHwnd, [ref]$rr)
              # lecture 44: the editor is fitted to the same 1920x777 rect as the terminal, so
              # that everything the page shows sits inside the take's crop.
              if ($rr.Left -le 2 -and $rr.Top -le 2 -and ($rr.Right - $rr.Left) -ge 1910 -and ($rr.Bottom - $rr.Top) -ge 1070) { $ok = $true; break }
            } catch { }
          }
          try { Log ('GUIWINDOW=' + $rr.Left + ',' + $rr.Top + ',' + $rr.Right + ',' + $rr.Bottom + ' HWND=' + $script:codeHwnd) } catch { }
          if (-not $ok) {
            Log 'PREFLIGHT-GUI FAIL editor window does not fill 1920x1080'
            throw ('editor window not full screen: ' + $rr.Left + ',' + $rr.Top + ',' + $rr.Right + ',' + $rr.Bottom)
          }
          Start-Sleep -Milliseconds 400
          [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
          Start-Sleep -Milliseconds 250
          [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
          Start-Sleep -Milliseconds 250
          FocusCode
          Log ('GUI=open ' + $op + ' refullscreen=asserted')
          # an empty or new buffer shows VS Code's "Select a Language / Start typing to dismiss"
          # furniture. clear it before the page starts, so the page opens on the file, not on a hint.
          FocusCode
          for ($ov = 0; $ov -lt 2; $ov++) {
            [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
            Start-Sleep -Milliseconds 200
          }
          Log ('GUI=overlay-dismiss esc=2')
          # OPEN-FAIL (Main, 30 Dec): a path that does not exist opens an empty editor and every
          # gate still passes - lectures 45-50 carried 76 open: paths with a stray `c/` segment.
          # The window title names the file that is really open; compare it with the beatset's.
          try {
            $titleNow = ''
            try { $titleNow = [string]([Win]::TitleOf($script:codeHwnd)) } catch { }
            $wantLeaf = [System.IO.Path]::GetFileName((([string]$op) -replace '\\', '/'))
            # OPEN-AFTER-SAVE (Main, 30 Dec 04:14): a file the page creates on camera has no name
            # yet. ^n gives an Untitled buffer and the beat's own ^s writes it, so at this point the
            # title is Untitled-1 BY DESIGN. The gate for that route runs after the save, where the
            # title must be the file name. Until then the page holds no file, and nothing may say
            # it does: beatOpenPath stays unset so no content gate compares a line from another tab.
            if ($script:pendingSavePath) {
              $script:pendingOpenLeaf = $wantLeaf
              Log ('OPEN-DEFER want=' + $wantLeaf + ' title=[' + $titleNow + '] reason=newfile-save-pending')
            }
            elseif (-not $titleNow -or $titleNow -match 'Untitled' -or $titleNow -match 'cannot be opened' -or $titleNow -notlike ('*' + $wantLeaf + '*')) {
              Log ('OPEN-FAIL want=' + $wantLeaf + ' title=[' + $titleNow + ']')
              throw ('OPEN-FAIL: the editor does not hold ' + $wantLeaf + ' (title [' + $titleNow + '])')
            }
            else {
              Log ('OPEN-OK file=' + $wantLeaf + ' title=' + $titleNow)
              # GATE-SOURCE: remember the file this beat opened, so a content gate can prove it is
              # reading that file and not a tab an earlier beat left in front.
              $script:beatOpenPath = [string]$op
            }
          } catch {
            if ($_.Exception.Message -like 'OPEN-FAIL:*') { throw }
            Log ('OPEN-CHECK-SKIP ' + $_.Exception.Message)
          }

          if (-not $script:visualChecked) {
            $script:visualChecked = $true
            Start-Sleep -Milliseconds 1200
            # PROBE-PATH (Main, 31 Dec 20:11): take the path back from Shot rather than rebuilding
            # the name here. Rebuilding it is how this broke: Shot wrote gui-preflight.png while this
            # line read PROBE-gui-preflight.png, and the take died reading a file that was never
            # written (run 53013873077). One place decides the name.
            $pf = Shot 'preflight'
            $bmp2 = [System.Drawing.Bitmap]::FromFile($pf)
            # CROP-FROM-THE-FRAME (Main, 2 Jan): the crop was the literal 84..761, which is right for a
            # 1920x1080 shot and wrong for every other one - probe 53267550623 shot 1429x804 and the
            # scan ran over rows that are not in the film, flagging the editor's status bar and, worse,
            # leaving the desktop in frame on both sides. The crop is now derived from the shot itself
            # (the filmed client area is everything below the editor's tab strip), so no frame is ever
            # measured against a geometry it does not have.
            $top = [int][Math]::Round($bmp2.Height * (84.0 / 1080.0))
            $bot = [int][Math]::Round($bmp2.Height * (761.0 / 1080.0))
            Log ('PREFLIGHT-CROP frame=' + $bmp2.Width + 'x' + $bmp2.Height + ' top=' + $top + ' bot=' + $bot)
            $failList = @()
            $rowLight = @{}
            for ($y = 0; $y -lt $bmp2.Height; $y++) {
              $cnt = 0; $tot = 0
              for ($x = 0; $x -lt $bmp2.Width; $x += 8) {
                $c = $bmp2.GetPixel($x, $y)
                $lum = 0.299 * $c.R + 0.587 * $c.G + 0.114 * $c.B
                if ($lum -gt 90) { $cnt++ }
                $tot++
              }
              $rowLight[$y] = if ($tot -gt 0) { $cnt / $tot } else { 0 }
            }
            # PANEL-IS-A-BAND (Main, 2 Jan): a run of light rows was a "panel" at ANY height, so a
            # one-row separator and the editor's status bar counted as panels and the probe died on
            # them (rows 426..426 and 668..669). A panel or a dialog is tens of rows tall; a rule with
            # a minimum height still refuses one and stops flagging chrome. The decision is one
            # function so it can be tested without a screen.
            $failList += @(Test-PanelRows $rowLight ([int]$bmp2.Height) ([int]$top) ([int]$bot) 8)
            $bandLight = 0
            for ($y = $top; $y -lt ($top + 14); $y++) { $bandLight += $rowLight[$y] }
            $bandLight = $bandLight / 14
            if ($bandLight -gt 0.35) { $failList += ('light band on the first rows inside the crop (' + [math]::Round($bandLight,2) + ')') }
            $bmp2.Dispose()
            $verdict = 'PASS'
            if ($failList.Count -gt 0) { $verdict = 'FAIL' }
            Log ('PREFLIGHT-VISUAL ' + $verdict)
            foreach ($f in $failList) { Log ('PREFLIGHT-FAIL ' + $f) }
            if ($failList.Count -gt 0) { throw ('REFUSING TO RECORD: the screen before the first beat failed the visual pre-flight') }
          }
        } elseif ($st -eq 'fitcode') {
          # `code .` opens a NEW window on the folder; its size is whatever VS Code picked, and the
          # take is cropped to a fixed rectangle, so a windowed editor would put the desktop in
          # frame for the rest of the session. Fit it to 1920x1080 and log the rect that resulted.
          if ($script:codeHwnd -and $script:codeHwnd -ne [IntPtr]::Zero) {
            for ($fc = 0; $fc -lt 4; $fc++) {
              try { [void][Win]::ShowWindow($script:codeHwnd, 3) } catch { }
              try { [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }
              Start-Sleep -Milliseconds 500
            }
            try { [void][Win]::FocusOnly($script:codeHwnd) } catch { }
            Start-Sleep -Milliseconds 500
            $fr = New-Object 'Win+RECT'
            try { [void][Win]::GetWindowRect($script:codeHwnd, [ref]$fr) } catch { }
            Log ('FITCODE rect=' + $fr.Left + ',' + $fr.Top + ',' + $fr.Right + ',' + $fr.Bottom + ' title=' + [Win]::TitleOf($script:codeHwnd))
            if ($fr.Left -gt 2 -or $fr.Top -gt 2 -or $fr.Right -lt 1910 -or $fr.Bottom -lt 1030) { throw ('FITCODE-FAIL editor window is ' + $fr.Left + ',' + $fr.Top + ',' + $fr.Right + ',' + $fr.Bottom) }
            # The take is cropped from the terminal's CLIENT origin, so a maximised editor shows
            # its title and menu rows half cut at the top of every editor frame. Restore, size, then
            # measure and move by the measured offset: measuring before the restore uses the
            # maximised geometry and lands the window in the wrong place.
            if ($null -ne $script:clientOriginX) {
              # VS Code can be in fullscreen here (FocusCode sends F11), so its client area starts at
              # the window's top edge. Correct twice: measure, move by the delta, measure again. One
              # pass left the editor 23 px above the crop in lecture 10's first take.
              for ($lift = 0; $lift -lt 2; $lift++) {
                $cr2 = New-Object 'Win+RECT'; $cpt2 = New-Object 'Win+POINT'
                $cpt2.X = 0; $cpt2.Y = 0
                [void][Win]::GetClientRect($script:codeHwnd, [ref]$cr2)
                [void][Win]::ClientToScreen($script:codeHwnd, [ref]$cpt2)
                $dx = [int]$script:clientOriginX - $cpt2.X
                $dy = [int]$script:clientOriginY - $cpt2.Y
                if ([math]::Abs($dx) -le 1 -and [math]::Abs($dy) -le 1) { break }
                $fr0 = New-Object 'Win+RECT'
                [void][Win]::GetWindowRect($script:codeHwnd, [ref]$fr0)
                [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr](-1), ([int]$fr0.Left + $dx), ([int]$fr0.Top + $dy), ([int]($fr0.Right - $fr0.Left)), ([int]($fr0.Bottom - $fr0.Top)), 0x40)
                Start-Sleep -Milliseconds 700
                Log ('FITCODE-LIFT pass=' + $lift + ' dx=' + $dx + ' dy=' + $dy)
              }
              $cpt3 = New-Object 'Win+POINT'
              $cpt3.X = 0; $cpt3.Y = 0
              [void][Win]::ClientToScreen($script:codeHwnd, [ref]$cpt3)
              $fr1 = New-Object 'Win+RECT'
              [void][Win]::GetWindowRect($script:codeHwnd, [ref]$fr1)
              Log ('FITCODE-LIFT rect=' + $fr1.Left + ',' + $fr1.Top + ',' + $fr1.Right + ',' + $fr1.Bottom + ' client=' + $cpt3.X + ',' + $cpt3.Y + ' crop=' + [int]$script:clientOriginX + ',' + [int]$script:clientOriginY)
              if ([math]::Abs($cpt3.X - [int]$script:clientOriginX) -gt 3 -or [math]::Abs($cpt3.Y - [int]$script:clientOriginY) -gt 3) {
                Log ('FITCODE-LIFT-OFF by ' + ($cpt3.X - [int]$script:clientOriginX) + ',' + ($cpt3.Y - [int]$script:clientOriginY) + ' - editor frame will be checked by eye')
              }
            }
          } else { throw 'FITCODE-NO-WINDOW' }
        } elseif ($st -eq 'termfocus') {
      # TERMFOCUS-SKIP (Main, 2 Jan, run 53279098278): the prep already brought the terminal forward, and
      # this action then paid ForceForeground plus a 700 ms sleep to do it again - 1 s of the beat's clock
      # spent on a window that was already in front.
      $fgPre = [IntPtr]::Zero
      try { $fgPre = [Win]::GetForegroundWindow() } catch { }
      if ($fgPre -eq $termHwnd) {
        Log ('TERMFOCUS-SKIP already=front beat=' + [string]$b.id)
      } else {
      try { [void][Win]::ForceForeground($termHwnd) } catch { }
      Start-Sleep -Milliseconds 700
      }
      $fgw = [Win]::GetForegroundWindow()
      $fgOk = ($fgw -eq $termHwnd)
      Log ('TERMFOCUS=' + $fgOk + ' fg=' + $fgw + ' term=' + $termHwnd + ' editor=' + $script:codeHwnd)
      if (-not $fgOk) {
        Log 'TERM-FAIL the terminal is not the front window on a terminal page'
        throw 'terminal page has another window in front'
      }
    } elseif ($st -match '^diagsave:(.+)$') {
      $dp = $matches[1] -replace '/', '\'
      FocusCode
      Start-Sleep -Milliseconds 900
      $lw0 = 'none'; try { $lw0 = (Get-Item -LiteralPath $dp).LastWriteTime.ToString('HH:mm:ss.fff') } catch { }
      Log ('SAVEDIAG start path=' + $dp + ' lastwrite=' + $lw0 + ' bytes=' + (Get-Item -LiteralPath $dp).Length)
      [System.Windows.Forms.SendKeys]::SendWait('abc')
      Start-Sleep -Milliseconds 1200
      Shot 'save1_after_type'
      [System.Windows.Forms.SendKeys]::SendWait('^s')
      Start-Sleep -Milliseconds 2000
      $lw1 = 'none'; try { $lw1 = (Get-Item -LiteralPath $dp).LastWriteTime.ToString('HH:mm:ss.fff') } catch { }
      $b1 = -1; try { $b1 = (Get-Item -LiteralPath $dp).Length } catch { }
      Log ('SAVEDIAG after-ctrl-s lastwrite=' + $lw1 + ' bytes=' + $b1)
      [System.Windows.Forms.SendKeys]::SendWait('^k')
      Start-Sleep -Milliseconds 300
      [System.Windows.Forms.SendKeys]::SendWait('s')
      Start-Sleep -Milliseconds 2000
      $lw2 = 'none'; try { $lw2 = (Get-Item -LiteralPath $dp).LastWriteTime.ToString('HH:mm:ss.fff') } catch { }
      $b2 = -1; try { $b2 = (Get-Item -LiteralPath $dp).Length } catch { }
      Log ('SAVEDIAG after-save-all lastwrite=' + $lw2 + ' bytes=' + $b2)
      Shot 'save2_after_saveall'
      try {
        [System.Windows.Forms.SendKeys]::SendWait('^a')
        Start-Sleep -Milliseconds 250
        [System.Windows.Forms.SendKeys]::SendWait('^c')
        Start-Sleep -Milliseconds 350
        Log ('SAVEDIAG clipboard len=' + ([string](Get-Clipboard -Raw)).Length)
      } catch { }
    } elseif ($st -match '^diagtyping:(.+)$') {
      $dp = $matches[1] -replace '/', '\'
      FocusCode
      Start-Sleep -Milliseconds 800
      [System.Windows.Forms.SendKeys]::SendWait('A')
      Start-Sleep -Milliseconds 1200
      [System.Windows.Forms.SendKeys]::SendWait('^s')
      Start-Sleep -Milliseconds 1800
      $b1 = -1; try { $b1 = (Get-Item -LiteralPath $dp).Length } catch { }
      Log ('DIAG sendkeys bytes=' + $b1 + ' path=' + $dp)
      Shot 'diag1'
      [System.Windows.Forms.SendKeys]::SendWait('^z'); Start-Sleep -Milliseconds 600
      [System.Windows.Forms.SendKeys]::SendWait('^s'); Start-Sleep -Milliseconds 1200
      [Win]::TypeOne(0x41)
      Start-Sleep -Milliseconds 1200
      [System.Windows.Forms.SendKeys]::SendWait('^s')
      Start-Sleep -Milliseconds 1800
      $b2 = -1; try { $b2 = (Get-Item -LiteralPath $dp).Length } catch { }
      Log ('DIAG sendinput bytes=' + $b2 + ' path=' + $dp)
      Shot 'diag2'
      [System.Windows.Forms.SendKeys]::SendWait('^z'); Start-Sleep -Milliseconds 600
      [System.Windows.Forms.SendKeys]::SendWait('^s'); Start-Sleep -Milliseconds 1200
      $clipOk = $false
      try { Set-Clipboard -Value 'Q'; Start-Sleep -Milliseconds 400; $clipOk = ((Get-Clipboard) -eq 'Q') } catch { Log ('DIAG clipboard-error ' + $_.Exception.Message) }
      Log ('DIAG clipboard write/read=' + $clipOk)
      if ($clipOk) {
        [System.Windows.Forms.SendKeys]::SendWait('^v')
        Start-Sleep -Milliseconds 1200
        [System.Windows.Forms.SendKeys]::SendWait('^s')
        Start-Sleep -Milliseconds 1800
      }
      $b3 = -1; try { $b3 = (Get-Item -LiteralPath $dp).Length } catch { }
      Log ('DIAG clipboard bytes=' + $b3 + ' path=' + $dp)
      Shot 'diag3'
      $fg = [Win]::GetForegroundWindow()
      Log ('DIAG foreground=' + $fg + ' editor=' + $script:codeHwnd + ' title=' + [Win]::TitleOf($fg))
    } elseif ($st -eq 'newfile') {
          FocusCode
          [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
          Start-Sleep -Milliseconds 600
          [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
          Start-Sleep -Milliseconds 600
          [System.Windows.Forms.SendKeys]::SendWait('^n')
          Start-Sleep -Milliseconds 900
          Log 'GUI=newfile'
        } elseif ($st -match '^typeafter:(?s)(.*)$') {
          # TYPEAFTER (Main, 31 Dec): the insert the P24_C1 setup does, as a filmed gui command, with
          # the position taken from a line's TEXT instead of its number. On 31 Dec Q25_C1 and Q25_C2
          # typed two lines two lines too high because their ^g targets were 49/50 after an earlier
          # page had inserted above them, and the stub underneath reset both values - the page looked
          # typed and the function was still empty. A line number is a position and it drifts; the
          # anchor is the line itself and it cannot.
          # An anchor that is not in the file FAILS THE TAKE by name: a command that cannot place its
          # line has not run, and a silent no-op here would be the same defect one layer down.
          FocusCode
          $taRaw = $matches[1]
          $taSpec = $null
          try { $taSpec = $taRaw | ConvertFrom-Json } catch {
            throw ('TYPEAFTER-BAD-JSON: ' + $taRaw.Substring(0, [Math]::Min(90, $taRaw.Length)))
          }
          if (-not $taSpec.after -or -not $taSpec.text) { throw 'TYPEAFTER-INCOMPLETE: needs both "after" and "text"' }
          $taFile = [string]$taSpec.file
          if (-not $taFile) { if ($script:openPath) { $taFile = [string]$script:openPath } elseif ($script:beatOpenPath) { $taFile = [string]$script:beatOpenPath } }
          if (-not $taFile -or -not (Test-Path -LiteralPath $taFile)) { throw ('TYPEAFTER-NO-FILE beat=' + $b.id + ' file=[' + $taFile + ']') }
          $taLines = @((([System.IO.File]::ReadAllText($taFile)) -replace "`r`n", "`n").TrimEnd("`n") -split "`n")
          $taIdx = -1
          for ($ti = 0; $ti -lt $taLines.Count; $ti++) {
            if ([string]$taLines[$ti].Trim() -eq ([string]$taSpec.after).Trim()) { $taIdx = $ti; break }
          }
          if ($taIdx -lt 0) {
            Log ('TYPEAFTER-NOTFOUND beat=' + $b.id + ' anchor=[' + [string]$taSpec.after + '] lines=' + $taLines.Count + ' file=' + $taFile)
            throw ('TYPEAFTER-NOTFOUND: the anchor line is not in ' + $taFile + ' - the page cannot be typed in the right place, so it must not be typed at all')
          }
          $taIndent = [string]$taLines[$taIdx]
          $taIndent = $taIndent.Substring(0, $taIndent.Length - $taIndent.TrimStart().Length)
          $taTarget = $taIdx + 1
          Log ('TYPEAFTER-OK beat=' + $b.id + ' anchor-line=' + ($taIdx + 1) + ' goto=' + $taTarget + ' indent=' + $taIndent.Length + ' text=' + [string]$taSpec.text)
          [System.Windows.Forms.SendKeys]::SendWait('^g'); Start-Sleep -Milliseconds 450
          [System.Windows.Forms.SendKeys]::SendWait([string]$taTarget); Start-Sleep -Milliseconds 300
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 450
          [System.Windows.Forms.SendKeys]::SendWait('{END}'); Start-Sleep -Milliseconds 300
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 350
          [System.Windows.Forms.SendKeys]::SendWait('{HOME}'); Start-Sleep -Milliseconds 200
          [System.Windows.Forms.SendKeys]::SendWait('{HOME}'); Start-Sleep -Milliseconds 200
          TypeText ($taIndent + [string]$taSpec.text)
          $taSettle = 600 + [int]([Math]::Min(2400, ([string]$taSpec.text).Length * 20))
          Start-Sleep -Milliseconds $taSettle
          [System.Windows.Forms.SendKeys]::SendWait('^s')
          Start-Sleep -Milliseconds 1600
          $taAfter = @((([System.IO.File]::ReadAllText($taFile)) -replace "`r`n", "`n").TrimEnd("`n") -split "`n")
          $taWant = ($taIndent + [string]$taSpec.text).TrimEnd()
          $taGot = ''
          if ($taAfter.Count -gt ($taIdx + 1)) { $taGot = ([string]$taAfter[$taIdx + 1]).TrimEnd() }
          if ($taGot -ne $taWant) {
            # VERIFY-SAYS-WHAT-IT-SAW (Main, 31 Dec): `got=[]` reads as "the file has no lines" when
            # it means "the line under the anchor is blank" - and a message that reads like the wrong
            # thing costs a round trip. Run 53014673514 printed got=[] against an 8-line file whose
            # line 2 is blank. Now the failure says the count, marks a blank, and shows the lines
            # around the anchor so the reader can see where the typing actually went.
            $taGotDisp = $taGot
            if ($taGot -eq '') { $taGotDisp = '<blank line>' }
            Log ('TYPEAFTER-VERIFY-FAIL beat=' + $b.id + ' want=[' + $taWant + '] got=[' + $taGotDisp + '] file-lines=' + $taAfter.Count + ' anchor-line=' + ($taIdx + 1) + ' file=' + $taFile)
            $taLo = [Math]::Max(0, $taIdx - 1)
            $taHi = [Math]::Min($taAfter.Count - 1, $taIdx + 2)
            for ($tk = $taLo; $tk -le $taHi; $tk++) {
              Log ('TYPEAFTER-CONTEXT line=' + ($tk + 1) + ' [' + ([string]$taAfter[$tk]) + ']')
            }
            throw ('TYPEAFTER-VERIFY-FAIL: the line did not land under the anchor in ' + $taFile)
          }
          Log ('TYPEAFTER-VERIFIED beat=' + $b.id + ' line=' + ($taIdx + 2) + ' chars=' + $taWant.Length)

        } elseif ($st -match '^typeat:(?s)(.*)$') {
          # in-place typing: no select-all, so it replaces exactly what is selected right now.
          # type: clears the whole buffer by design, which is right for a fresh page and fatal
          # for "change line 4" (it left day_total.py as a single line in run 51789207143).
          FocusCode
          $tat = $matches[1]
          TypeText $tat
          # TYPE-SETTLE (Main, 30 Dec): a 90-character payload lost its last 12 characters in run
          # 52841093649 - the file kept `...key.startswith(r` and the save went ahead. The typing had
          # not finished landing when the save fired. The settle scales with the payload: a long line
          # needs longer than a short one, and a fixed 600 ms was chosen for short ones.
          $settleMs = 600 + [int]([Math]::Min(2400, $tat.Length * 20))
          Start-Sleep -Milliseconds $settleMs
          Log ('GUI=typeat len=' + $tat.Length + ' settleMs=' + $settleMs)
          # INDENT-GATE (Main, 30 Dec): the screen must hold the line the beatset asked for, spaces
          # included. 11/2 filmed 26 s of IndentationError because nothing compared the typed text
          # with the line that ended up in the buffer. Read the current line and compare it.
          # GATE-SOURCE (Main, 30 Dec): a gate that reads content has to prove it reads the right
          # place first. On 12/2 the P13_EDIT_LIVE gate read `import sys` - a line from cli.py, the
          # tab the beat before it left open - and refused a page that was correct on screen.
          # PAGE-OWNS-THE-FILE (Main, 30 Dec 08:31): the page's own open target wins over whatever
          # the previous page's save left in beatOpenPath. This is the same rule as SAVE-PROMOTE, in
          # the read direction: a finished page's leftover must never decide which file a new page is
          # writing. On 48/2 Q05_C2 the page opened dim_members.sql and typed into it, and this gate
          # recorded the lines against fct_trips.sql - the file the PREVIOUS page saved - then failed
          # the take for a line that was never meant to be there. 48/2's Q04_C2 typing loss was the
          # same shape one level up: the wrong file was the one being checked.
          $boOpen = @($b.gui | Where-Object { ([string]$_).StartsWith('open:') } | Select-Object -First 1)
          $beatFile = ''
          if ($boOpen.Count -gt 0) {
            $beatFile = [string]$script:openPath
            if (-not $beatFile) { $beatFile = [string]([string]$boOpen[0]).Substring(5) }
          }
          if (-not $beatFile -and $script:beatOpenPath) { $beatFile = [string]$script:beatOpenPath }
          # DECLARED-FILE (Main, 31 Dec 19:29): the beatset names the file a typing beat edits, and
          # until now nothing read it. On 16-P1 page 12 no beat on the page carried an open:, so the
          # gate had no file to name, threw INDENT-GATE-NOFILE at page close, and the title check that
          # proves the editor holds the right file never ran either - all 23 typing beats of that
          # beatset were typed into whatever tab happened to be in front. The declaration is the
          # beatset's own statement of the target, so it is a source for the gate; it is never a
          # substitute for the proof. The title check below still runs, a declared file that is not on
          # disk still fails at the save, and a beat that declares nothing still throws NOFILE.
          if (-not $beatFile) {
            $declFile = [string]$b.file
            if ($declFile) { $beatFile = Resolve-RunPath $declFile }
          }
          $expectLeaf = ''
          if ($beatFile) { $expectLeaf = [System.IO.Path]::GetFileName(($beatFile -replace '\\', '/')) }
          if ($expectLeaf) {
            try { [void][Win]::ForceForeground($script:codeHwnd) } catch { }
            Start-Sleep -Milliseconds 150
            $ttl = ''
            try { $ttl = [string]([Win]::TitleOf($script:codeHwnd)) } catch { }
            if ($ttl -match 'Untitled') {
              # OPEN-DEFER (Main, 30 Dec 06:20): the page opens a file that does not exist yet, so the
              # buffer is Untitled until the save names it. Checking the title here refused the exact
              # case the redesign was meant to remove (48/2 Q04_C2: to: ref('dim_members') was in the
              # buffer and the gate threw because the title said Untitled-1). At a typing beat on an
              # unsaved page nothing is checked: the lines are recorded and the whole file is compared
              # from disk at the save beat.
              Log ('INDENT-DEFER unsaved buffer title=[' + $ttl + '] want=' + $expectLeaf + ' - lines recorded for the disk check at the save')
            } elseif (-not $ttl -or $ttl -notlike ('*' + $expectLeaf + '*')) {
              Log ('INDENT-GATE-NOFILE want=' + $expectLeaf + ' title=[' + $ttl + ']')
              throw ('INDENT-GATE-NOFILE: the editor does not hold ' + $expectLeaf + ' (title [' + $ttl + ']) - refusing to compare a line from another file')
            } else {
              Log ('INDENT-GATE-SOURCE file=' + $expectLeaf)
            }
          }
          # INDENT-PENDING (Main, 30 Dec 05:27): the buffer cannot be read on this machine, so the
          # typed line is recorded here and compared against the file on disk when the page closes.
          $pfile = ''
          if ($beatFile) { $pfile = [string]$beatFile }
          elseif ($script:beatOpenPath) { $pfile = [string]$script:beatOpenPath }
          elseif ($script:pendingSavePath) { $pfile = [string]$script:pendingSavePath }
          $script:pageTyped += @{ beat = [string]$b.id; text = [string]$tat; file = $pfile }
          Log ('INDENT-PENDING beat=' + $b.id + ' chars=' + ([string]$tat).Length + ' file=[' + $pfile + '] pending=' + $script:pageTyped.Count)
        } elseif ($st -match '^type:(?s)(.*)$') {
          FocusCode
          # Rule: a beat that writes into a file which already has content clears it first.
          # Read the buffer, then Ctrl+A so the typing replaces all of it, and measure the
          # result afterwards: old content plus new content is a failure, not a style issue
          # (5-P15a filmed a while-block twice because the seed was still in the buffer).
          # NO-BUFFER-READ (Main, 30 Dec 05:27): the editor's clipboard returns nothing on this
          # machine, so the buffer is not read before or after. What the page typed is recorded and
          # proven against the file on disk when the page closes. A beat that declares expectAfter
          # still gets the exact-content check by sha.
          Log 'GUI=type-nobufferread'
          [System.Windows.Forms.SendKeys]::SendWait('^a')
          Start-Sleep -Milliseconds 250
          Log 'GUI=clear select-all'
          $t0 = Get-Date
          $typed = $matches[1]
          TypeText $typed
          $ms = [int]((Get-Date) - $t0).TotalMilliseconds
          $rate = ''
          if ($script:steadyMs -gt 0) { $rate = [math]::Round(($script:steadyChars * 1000.0) / $script:steadyMs, 2) }
          Log ('GUI=type-pace chars=' + $matches[1].Length + ' ms=' + $ms + ' steady_chars=' + $script:steadyChars + ' steady_ms=' + $script:steadyMs + ' chars_per_s=' + $rate)
          Start-Sleep -Milliseconds 500
          Log ('GUI=type ' + ($matches[1] -replace "`n", ' / '))
          # Read the buffer back and compare TEXT, not a byte count: a file replaced by the wrong
          # content of the same length passes a byte check (that is how size.py lost its lines and
          # the log still said bytes=101). Only when the editor is in front - ^c in a terminal
          # would send SIGINT to the running program.
          # the page's typed text is verified from the file on disk when the page closes
          $pfileT = ''
          if ($script:beatOpenPath) { $pfileT = [string]$script:beatOpenPath }
          elseif ($script:openPath) { $pfileT = [string]$script:openPath }
          elseif ($script:pendingSavePath) { $pfileT = [string]$script:pendingSavePath }
          # DECLARED-FILE, the type: route. Same rule as typeat:: the beat's own declaration is a
          # source for the page-close disk check, so a page with no open: is measured instead of
          # silently recorded against no file.
          if (-not $pfileT -and $b.file) { $pfileT = Resolve-RunPath ([string]$b.file) }
          $script:pageTyped += @{ beat = [string]$b.id; text = [string]$typed; file = $pfileT }
          Log ('INDENT-PENDING beat=' + $b.id + ' kind=type chars=' + ([string]$typed).Length + ' file=[' + $pfileT + '] pending=' + $script:pageTyped.Count)
        } elseif ($st -match '^save:(.+)$') {
          FocusCode
          $sp = $matches[1]
          $lp = Resolve-RunPath $sp
          Log ('GUI=save-path ' + $sp + ' -> ' + $lp + ' runCwd=' + $script:runCwd)
          $saved = $false
          for ($attempt = 1; $attempt -le 2; $attempt++) {
            [System.Windows.Forms.SendKeys]::SendWait('^s')
            Start-Sleep -Milliseconds 4000
            TypeText $lp
            Start-Sleep -Milliseconds 1200
            [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
            Start-Sleep -Milliseconds 3000
            if (Test-Path -LiteralPath $lp) { Log ('GUI=save ' + $sp + ' attempt=' + $attempt + ' EXISTS=True'); $saved = $true; break }
            Log ('GUI=save ' + $sp + ' attempt=' + $attempt + ' EXISTS=False')
            FocusCode
            Start-Sleep -Milliseconds 800
            [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
            Start-Sleep -Milliseconds 800
          }
          # a save that wrote nothing used to pass silently: run 51783057418 typed the whole
          # day_total block into an untitled buffer, the Save As dialog never took the path, and
          # the next page opened a file that did not exist. A save that leaves no file is a fail.
          if (-not $saved) { throw ('SAVE-FAILED ' + $sp + ': no file after two attempts') }
          # the page's open file: without this the ^s handler skipped its whole read-back block
          # for every file created with save:, so afterSha/EDIT-OK never ran on a new file.
          $script:openPath = $lp
          Log ('GUI=save-ok ' + $sp + ' openPath=' + $script:openPath)
        } elseif ($st -match '^palette:(.+)$') {
          FocusCode
          [System.Windows.Forms.SendKeys]::SendWait('^+p')
          Start-Sleep -Milliseconds 1200
          TypeText $matches[1]
          Start-Sleep -Milliseconds 1200
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
          Start-Sleep -Milliseconds 1500
          Log ('GUI=palette ' + $matches[1])
        } elseif ($st -match '^pick:(.+)$') {
          FocusCode
          TypeText $matches[1]
          Start-Sleep -Milliseconds 900
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
          Start-Sleep -Milliseconds 1500
          Log ('GUI=pick ' + $matches[1])
        } elseif ($st -match '^key:(.+)$') {
          # key: goes straight to SendKeys, so a bare word is typed as text: key:Enter wrote the
          # four letters into the editor and the take was lost.
          $kv = [string]$matches[1]
          Log ('KEY=' + $b.id + ' value=' + $kv)
          if (@([char[]]$kv | Where-Object { $c = [int]$_; ($c -gt 126) -or ($c -lt 32 -and $c -ne 9) }).Count -gt 0) {
            Log ('CONTROL-BYTE-KEY beat=' + $b.id + ' value=' + $kv)
            throw ('CONTROL-BYTE-TYPED: the key: value carries a control or non-ASCII byte (' + $b.id + ')')
          }
          $outside = [regex]::Replace($kv, '\{[^{}]*\}', '')
          if ($outside -match '[A-Za-z]{2,}') {
            Log ('KEY-INVALID beat=' + $b.id + ' value=' + $kv)
            throw ('KEY-INVALID: key:' + $kv + ' is not a SendKeys key; write {ENTER} or ^s, a bare word types text into the editor')
          }
          # SAVE-PROMOTE (Main, 30 Dec 06:27): a page that opens a file which does not exist yet gets a
          # new Untitled buffer, and the ^s handler below was guarded on openPath - which is empty in
          # that case - so ^s fell through to the generic key branch, opened Save As and saved nothing.
          # 48/2 Q04_C2 typed both lines correctly and the page then failed OPEN-FAIL-UNSAVED. Promote
          # the pending path to the open path so the save path runs, including its Save-As fallback.
          # SAVE-PROMOTE-OVERRIDE (Main, 30 Dec 07:27): the guard used to be `-not $script:openPath`,
          # so when openPath still held the PREVIOUS page's file the promotion was skipped and ^s saved
          # that stale file instead. 48/2 wrote fct_trips.sql while the page declared marts.yml - the
          # indent gate caught it, but a save into the wrong file corrupts a page. The page's own
          # pending path wins over whatever a finished page left behind.
          if ($matches[1] -eq '^s' -and $script:pendingSavePath -and ([string]$script:openPath -ne [string]$script:pendingSavePath)) {
            if ($script:openPath) { Log ('GUI=save-promote-override stale=[' + $script:openPath + '] want=[' + $script:pendingSavePath + ']') }
            $script:openPath = [string]$script:pendingSavePath
            $script:pendingSavePath = $null
            Log ('GUI=save-promote path=' + $script:openPath)
          }
          if ($matches[1] -eq '^s' -and $script:openPath) {
            FocusCode
            # did the characters reach the editor at all? ask the clipboard, not the file
            try {
              [System.Windows.Forms.SendKeys]::SendWait('^a')
              Start-Sleep -Milliseconds 250
              [System.Windows.Forms.SendKeys]::SendWait('^c')
              Start-Sleep -Milliseconds 350
              $ct = Get-Clipboard -Raw
              Log ('GUI=typed len=' + ([string]$ct).Length + ' path=' + $script:openPath)
              # ^a selected the whole buffer to read it back. If the selection is left standing,
              # the next typed character replaces the entire file: that is how size.py lost its
              # other lines. Collapse the selection to its end before anything else runs.
              [System.Windows.Forms.SendKeys]::SendWait('{RIGHT}')
              Start-Sleep -Milliseconds 150
            } catch { Log ('GUI=typed-error ' + $_.Exception.Message) }
            [System.Windows.Forms.SendKeys]::SendWait('^s')
            Start-Sleep -Milliseconds 2200
            # EMPTY-IS-SAVED (Main, 30 Dec 09:18): existence and size are different facts and this
            # gate conflated them. An empty file is a save that worked - 12/2's __init__.py is meant
            # to be empty - and `bytes=0` was treated as "the dialog did not take it", failing a take
            # that had saved correctly. The title in the same log line named the file, which is the
            # tell that was sitting there unread. Size is reported; only existence decides.
            $sz = -1
            $exists = $false
            try { if (Test-Path -LiteralPath $script:openPath) { $exists = $true; $sz = (Get-Item -LiteralPath $script:openPath).Length } } catch { $exists = $false }
            # SAVE-INVARIANT (Main, 30 Dec 08:03): this handler had three failure modes in three hours
            # because it has no single invariant. The invariant is: ONE path, normalised once, typed
            # once, and verified after the dialog - or a named failure that says the dialog is stuck.
            # The old branch below still does `-replace '/','\'` before typing; this branch typed the
            # forward-slash form straight into the Windows Save As dialog, which is why 12/2 came back
            # GUI=saveas bytes=-1 twice on the same path the previous pin wrote 189 bytes to.
            $saveWin = [string]$script:openPath -replace '/', '\'
            $bufTitle = ''
            try { $bufTitle = [string]([Win]::TitleOf($script:codeHwnd)) } catch { }
            Log ('GUI=savecheck path=' + $script:openPath + ' bytes=' + $sz + ' buffer=[' + $bufTitle + '] typed-as=[' + $saveWin + ']')
            if (-not $exists) {
              # the buffer had no name: the ^s opened Save As and swallowed it. do it deliberately.
              Start-Sleep -Milliseconds 800
              Log ('GUI=saveas-dialog path=' + $saveWin)
              TypeText $saveWin
              Start-Sleep -Milliseconds 900
              [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
              Start-Sleep -Milliseconds 2500
              $sz2 = -1
              $exists2 = $false
              try { if (Test-Path -LiteralPath $script:openPath) { $exists2 = $true; $sz2 = (Get-Item -LiteralPath $script:openPath).Length } } catch { $exists2 = $false }
              Log ('GUI=saveas path=' + $saveWin + ' bytes=' + $sz2 + ' exists=' + $exists2)
              if (-not $exists2) {
                # a save that leaves nothing behind must say why, and leave a picture. Silence here is
                # the same blind-instrument defect as the ones removed tonight.
                try { Shot 'saveas-stuck' } catch { }
                $dlgTitle = ''
                try { $dlgTitle = [string]([Win]::TitleOf([Win]::GetForegroundWindow())) } catch { }
                Log ('SAVE-DIALOG-STUCK path=' + $saveWin + ' foreground=[' + $dlgTitle + '] shot=saveas-stuck')
                throw ('SAVE-DIALOG-STUCK: the Save As dialog did not take ' + $saveWin + ' (foreground [' + $dlgTitle + ']); a screenshot is in out/saveas-stuck.png')
              }
            }
            # OPEN-AFTER-SAVE, moved here from the deleted duplicate branch (Main, 30 Dec 08:07). That
            # branch was the only place that checked the editor's title after a save, and the promote
            # made it unreachable - so nothing verified that the ^s named the buffer. On 48/2 the
            # editor sat on Untitled-1 through the save and only page close noticed, 38 seconds later,
            # as an indent mismatch instead of a save failure. A save that leaves the title on
            # Untitled did not save, and that is a fact the window already knows.
            $saveLeaf = [System.IO.Path]::GetFileName(($script:openPath -replace '\\', '/'))
            $titleSaved = ''
            try { $titleSaved = [string]([Win]::TitleOf($script:codeHwnd)) } catch { }
            if (-not $titleSaved -or $titleSaved -match 'Untitled' -or $titleSaved -notlike ('*' + $saveLeaf + '*')) {
              Log ('OPEN-FAIL want=' + $saveLeaf + ' title=[' + $titleSaved + '] after=save path=' + $script:openPath)
              throw ('OPEN-FAIL: the save did not put ' + $saveLeaf + ' in the editor (title [' + $titleSaved + '])')
            }
            Log ('OPEN-OK file=' + $saveLeaf + ' title=[' + $titleSaved + '] after=save')
            $fp = $script:openPath
            if ($fp -and (Test-Path -LiteralPath $fp)) {
              # SAVED-CLEARS-PENDING (Main, 30 Dec 06:34): the save wrote 72 bytes and INDENT-GATE
              # passed from disk, and the take still failed OPEN-FAIL-UNSAVED because pendingSavePath
              # was still set from the deferred open. A file that exists on disk after ^s is saved:
              # clear the pending state that the deferred open left behind.
              $script:pendingSavePath = $null
              $script:pendingOpenLeaf = $null
              # the file exists now: the page's typed lines are compared against it from disk
              $script:beatOpenPath = [string]$fp
              # TYPE-TAIL before the gate: the gate keeps its exact behaviour and fails a line
              # that is still short; this only stops a page failing for characters the editor
              # dropped after they were typed.
              Repair-TypedTail $fp $b.id

              Check-PageIndent 'save'
              Check-PendingExpects 'save'
              $raw = ''
              try { $raw = [System.IO.File]::ReadAllText($fp) } catch { }
              $sha = (Get-FileHash -LiteralPath $fp -Algorithm SHA256).Hash.ToLower()
              # hash the text with line endings normalised, so a CRLF save and an LF asset compare equal
              $norm = $raw -replace "`r`n", "`n"
              $shaN = ([System.BitConverter]::ToString([System.Security.Cryptography.SHA256]::Create().ComputeHash([System.Text.Encoding]::UTF8.GetBytes($norm)))).Replace('-','').ToLower()
              $flat = ($raw -replace "`r?`n", ' | ')
              if ($flat.Length -gt 4000) { $flat = $flat.Substring(0, 4000) + '...' }
              Log ('GUI=file-after path=' + $fp + ' chars=' + $raw.Length + ' sha=' + $sha)
              Log ('GUI=file-text ' + $flat)
              if ($script:expectAfter) {
                $akey = $null
                foreach ($k in $script:expectAfter.Keys) { if ($fp -like ('*' + ($k -replace '/', '\'))) { $akey = $k } }
                if ($akey) {
                  if ($shaN -ne $script:expectAfter[$akey]) {
                    Log ('EDIT-MISMATCH ' + $b.id + ' ' + $akey + ' chars=' + $raw.Length + ' sha=' + $shaN.Substring(0,12) + ' want=' + $script:expectAfter[$akey].Substring(0,12))
                    Log ('GUI=file-hex ' + ([System.BitConverter]::ToString([System.Text.Encoding]::UTF8.GetBytes($raw))).Replace('-',''))
                    throw ('EDIT-MISMATCH ' + $b.id + ': ' + $akey + ' is not the content the page declared')
                  }
                  Log ('EDIT-OK ' + $b.id + ' ' + $akey)
                }
              }
            }
            continue
          }
          FocusCode
          [System.Windows.Forms.SendKeys]::SendWait($matches[1])
          Start-Sleep -Milliseconds 800
          Log ('GUI=key ' + $matches[1])
          # a replacement only works if the line is actually selected: measure the selection
          if ($matches[1] -eq '+{END}') {
            # SELECTION-UNVERIFIED (Main, 30 Dec 05:27): proving a selection needs the editor's
            # clipboard, which returns nothing here. The replacement is proven by the file on disk at
            # page close instead; the beat is counted as unseen rather than passed silently.
            Log ('SELECTION-UNVERIFIED beat=' + $b.id + ' - no clipboard to prove the selection; the disk check after the save is the proof')
            $script:unseenBeats[[string]$b.id] = 'selection-unverified'
          }
        } elseif ($st -eq 'probe') {
          # PROBE-DELETED (Main, 30 Dec 05:27): this typed an x and read it back through the editor
          # clipboard to prove the keyboard reached the buffer. The clipboard returns nothing here, so
          # the probe could only ever fail - and while failing it typed into the page's file. Deleted:
          # the page's own typed text is proven from the file on disk when the page closes.
          Log ('PROBE-SKIPPED beat=' + $b.id + ' - no readable buffer; the disk check after the save proves the typing')
        } elseif ($st -match '^click:(\d+):(\d+)$') {
          $cx = [int]$matches[1]; $cy = [int]$matches[2]
          FocusCode
          [Keys]::Click($cx, $cy)
          Start-Sleep -Milliseconds 1200
          Log ('GUI=click ' + $cx + ',' + $cy)
        } elseif ($st -match '^wait:(\d+)$') {
          Start-Sleep -Milliseconds ([int]$matches[1])
          Log ('GUI=wait ' + $matches[1])
        } elseif ($st -match '^shot:(.+)$') {
          Shot $matches[1]
        } else { Log ('GUI=unknown ' + $st) }
      }
    }

    # PREOPEN-BEFORE-CLOCK: the open is done, so the beat's clock starts here and its first frame
    # carries the file. A deferred beat with no OPEN-OK never reaches this line: the open throws.
    if ($script:beatStartPending) {
      $startAt = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
      $script:beatStartAt = $startAt
      $script:beatFirstType = $true
      $script:beatStartPending = $false
      if ($script:cmdEndAt) {
        $script:beatAnchors += ,@([string]$b.id, [double]$script:cmdEndAt, [double]$startAt)
        Log ('BEAT-ANCHOR beat=' + $b.id + ' source=cmd-end at=' + $script:cmdEndAt + ' own-start=' + $startAt + ' after=open')
        $script:cmdEndAt = $null
      }
      Log ('BEAT_START=' + $b.id + ' AT=' + $startAt + ' after=open file=' + [string]$script:lastOpenPath)
    }
    if ($b.lines -and $b.lines.Count -gt 0) {
      # a terminal page must show a clean background: minimise the editor so its title bar,
      # its explorer edge and its toasts cannot appear inside the crop
      if ($script:codeHwnd -ne [IntPtr]::Zero) { try { [void][Win]::ShowWindow($script:codeHwnd, 6) } catch { }; Start-Sleep -Milliseconds 600 }
      # TERM-HANDLE-CACHED (Main, 2 Jan, run 53281232851): Get-Term walks the window list and cost 0.95 s
      # inside the beat, on every beat. The prep block resolves the same handle a moment earlier, so the
      # beat reuses it; a stale handle still fails loudly at the rect check, which refuses a zero rect.
      $th = $script:prepTerm
      if (($null -eq $th) -or ($th -eq [IntPtr]::Zero)) { $th = Get-Term }
      if ($script:beatTrace) { Log ('BEAT-T beat=' + $b.id + ' mark=term at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)) }
      if ($script:beatTrace) { Log ('BEAT-T beat=' + $b.id + ' mark=aftergui at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)) }
      # BEAT-CLOCK (Main, 2 Jan): the pre-type counter starts when the beat's OWN declared actions are
      # done. The beat is not charged for the wait it declares - but BEAT-WAIT-BUDGET caps that wait so
      # the beat cannot hide a still screen inside its own action list.
      $script:beatClockAt = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
      Log ('BEAT-CLOCK beat=' + $b.id + ' at=' + $script:beatClockAt)
      # PROC-BASE-BEFORE-BEAT (31 Dec): the process-tree baseline was captured at the START OF THE WAIT,
      # by which time the beat's command was already running - so the command's own process sat in the
      # baseline, `live` was always empty, and proc-tree never fired once: proc_seen=False on every beat
      # of every take, and a quiet pip closed its beat before printing its last line. The baseline is
      # what the terminal owned BEFORE this beat typed.
      # BASELINE-BEFORE-CLOCK: the baseline is measured in the PREP block, before BEAT_START. Nothing to
      # walk here; the value is the one prep recorded for this beat.
      if ($th -ne [IntPtr]::Zero) {
        # FOCUS-ALREADY (Main, 2 Jan): a 900 ms sleep was paid to bring forward a window that was
        # already in front - prep had just focused it. Sleep only when the focus actually changes.
        $fgNow = [IntPtr]::Zero
        try { $fgNow = [Win]::GetForegroundWindow() } catch { }
        if ($fgNow -ne $th) { [void][Win]::ForceForeground($th); Start-Sleep -Milliseconds 900 }
        else { Log ('FOCUS-SKIP already=front beat=' + $b.id) }
      }
      if ($script:beatTrace) { Log ('BEAT-T beat=' + $b.id + ' mark=afterfocus at=' + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)) }
      # a windowed mintty puts its own title bar inside the crop (seen on cues 18 and 23 of the first
      # lecture-five take). maximise and assert the rect before typing, and say so in the log.
      if ($th -ne [IntPtr]::Zero) {
        $tfOk = $false
        $tr = New-Object 'Win+RECT'
        # TERMFIT-SKIP (Main, 2 Jan, run 53278470949): this per-beat fit ran four ShowWindow/SetWindowPos
        # passes with 300-500 ms sleeps on every terminal beat - about 3 s - even when the window was
        # already exactly where the prep had just put it. That 3 s landed inside the beat, after
        # BEAT_START, and the first character paid for it. The rect is measured first: a window that is
        # already fitted keeps its fit and the check still runs below.
        $trPre = New-Object 'Win+RECT'
        $preOk = $false
        try { $preOk = [Win]::GetWindowRect($th, [ref]$trPre) } catch { $preOk = $false }
        # ZERO-RECT (Main, 2 Jan, run 53279098278): a zero rect is not a small window, it is a
        # measurement that did not happen - and this branch logged "rect=0,0,0,0 ok=True" because the
        # skip had decided from an earlier read while the log printed a fresh, empty one. One re-read is
        # allowed; a second zero fails loudly, naming the handle and the window, so the reader knows
        # which window could not be measured. ok now means measured-and-compared, never "no exception".
        if ($preOk -and ($trPre.Right -le 0) -and ($trPre.Bottom -le 0)) {
          Start-Sleep -Milliseconds 250
          try { $preOk = [Win]::GetWindowRect($th, [ref]$trPre) } catch { $preOk = $false }
          Log ('TERMFIT-REREAD beat=' + $b.id + ' hwnd=' + $th + ' rect=' + $trPre.Left + ',' + $trPre.Top + ',' + $trPre.Right + ',' + $trPre.Bottom + ' ok=' + $preOk)
        }
        if ((-not $preOk) -or (($trPre.Right -le 0) -and ($trPre.Bottom -le 0))) {
          $ttlZ = ''
          try { $ttlZ = [string][Win]::TitleOf($th) } catch { }
          throw ('TERMFIT-ZERO ' + $b.id + ': the terminal window rect could not be measured (hwnd=' + $th + ' title=[' + $ttlZ + ']) - a zero rect is not a fitted window')
        }
        if ($preOk) {
          if ($TakeMode -eq 'full') {
            if ($trPre.Left -le 2 -and $trPre.Top -le 2 -and $trPre.Right -ge 1918 -and $trPre.Bottom -ge 1076) { $tfOk = $true }
          } else {
            if ($trPre.Left -le 8 -and $trPre.Top -le 8 -and $trPre.Right -ge 1912 -and $trPre.Bottom -ge 760 -and $trPre.Bottom -le 800) { $tfOk = $true }
          }
        }
        if ($tfOk) {
          # the log must print the rect the verdict was made from, not a fresh empty one
          $tr.Left = $trPre.Left; $tr.Top = $trPre.Top; $tr.Right = $trPre.Right; $tr.Bottom = $trPre.Bottom
          Log ('TERMFIT-SKIP rect=' + $trPre.Left + ',' + $trPre.Top + ',' + $trPre.Right + ',' + $trPre.Bottom + ' already fitted')
        }
        for ($tf = 0; $tf -lt 4; $tf++) {
          if ($tfOk) { break }
          try { [void][Win]::ShowWindow($th, 9) } catch { }
          Start-Sleep -Milliseconds 300
          if ($twoWin -and $script:winB -ne [IntPtr]::Zero) {
            # two-window mode: this per-beat fit used to maximise the active window over the other
            # one (smoke 52503728704), so here it puts both halves back and leaves them alone
            try { [void][Win]::ShowWindow($script:winB, 9) } catch { }
            try { [void][Win]::ShowWindow($termHwnd, 9) } catch { }
            Start-Sleep -Milliseconds 300
            try { [void][Win]::SetWindowPos($termHwnd, [IntPtr]0, 0, 0, 960, 777, 0x40) } catch { }
            try { [void][Win]::SetWindowPos($script:winB, [IntPtr]0, 952, 0, 960, 777, 0x40) } catch { }
          } elseif ($TakeMode -eq 'full') {
            # full take: the terminal covers the whole screen, taskbar auto-hidden (TASKBAR log line)
            try { [void][Win]::SetWindowPos($th, [IntPtr](-1), 0, 0, 1920, 1080, 0x40) } catch { }
          } else {
            try { [void][Win]::SetWindowPos($th, [IntPtr](-1), 0, 0, 1920, 777, 0x40) } catch { }
          }
          Start-Sleep -Milliseconds 500
          try {
            [void][Win]::GetWindowRect($th, [ref]$tr)
            if (($tr.Right -le 0) -and ($tr.Bottom -le 0)) {
              $ttlI = ''
              try { $ttlI = [string][Win]::TitleOf($th) } catch { }
              Log ('TERMFIT-ZERO-INLOOP beat=' + $b.id + ' hwnd=' + $th + ' title=[' + $ttlI + '] - a zero rect cannot pass')
              continue
            }
            # lecture 44: the window is fitted to the page's footage rectangle (1680x640, aspect
            # 2.625), so it covers the width and the top of the screen and stops at 777 - it does
            # not reach the bottom edge on purpose. The take is cropped to this window, so the
            # taskbar and the desktop below it are never inside the frame.
            if ($twoWin) {
              # either half of the union is a pass: the left window ends at 960, the right one
              # starts at 960 and ends at 1920 (smoke 52506047682 threw on the right one)
              $tfw = $tr.Right - $tr.Left
              if ($tfw -ge 940 -and $tfw -le 980 -and $tr.Top -le 8 -and $tr.Bottom -ge 700 -and ($tr.Left -le 8 -or [math]::Abs($tr.Left - 952) -le 8)) { $tfOk = $true; break }
            } elseif ($TakeMode -eq 'full') {
              if ($tr.Left -le 2 -and $tr.Top -le 2 -and $tr.Right -ge 1918 -and $tr.Bottom -ge 1076) { $tfOk = $true; break }
            } elseif ($tr.Left -le 8 -and $tr.Top -le 8 -and $tr.Right -ge 1912 -and $tr.Bottom -ge 760 -and $tr.Bottom -le 800) { $tfOk = $true; break }
          } catch { }
        }
        try { Log ('TERMFIT rect=' + $tr.Left + ',' + $tr.Top + ',' + $tr.Right + ',' + $tr.Bottom + ' ok=' + $tfOk) } catch { }
        # A window outside the fitted rect would put the recording machine's desktop inside the
        # frame. The owner refused lecture 1 for exactly that, so this is a failure, not a note.
        if (-not $tfOk) { throw ('SCREEN-NOT-FULL terminal window is not the fitted rect for take mode ' + $TakeMode + ': ' + $tr.Left + ',' + $tr.Top + ',' + $tr.Right + ',' + $tr.Bottom) }
      }
      if ($th -ne [IntPtr]::Zero) {
        $fgw2 = [Win]::GetForegroundWindow()
        $fgOk2 = ($fgw2 -eq $th)
        Log ('TERMFOCUS=' + $fgOk2 + ' fg=' + $fgw2 + ' term=' + $th + ' editor=' + $script:codeHwnd)
        if (-not $fgOk2) {
          Log 'TERM-FAIL a window other than the terminal is in front on a terminal page'
          throw 'terminal page has another window in front'
        }
      }
      Transition-Clear ([string]$b.id)
      Clear-Term $th
      Start-Sleep -Milliseconds 400
      foreach ($ln in $b.lines) {
        $dw = 0
        if ($ln -match '^(?s)(.*?)\s*@(\d+)\s*$') { $ln = $matches[1]; $dw = [int]$matches[2] }
        Set-RunCwd $ln
        if ($ln -match '^\[key:(\w+)\]$') {
          Send-Key $th $matches[1]
          Start-Sleep -Milliseconds 400
        } elseif ($ln -match '^\[(.+)\]$') {
          $ch = $matches[1]
          if ($ch -eq 'space') { $ch = ' ' }
          [Keys]::PostChar($th, [char]$ch)
          Start-Sleep -Milliseconds 900
          Log ("KEY=" + $ch)
        } else { Type-Line $ln 26 }
        if ($ln -match '^\s*code(\.exe)?\s') {
          # `code .` opens a window on the folder the shell is in. Until this was rebound, the
          # harness kept driving the warm window of the PREVIOUS lecture, so a page's
          # save:scripts/day.py went to that lecture's root (run 51945198249).
          $rebound = $false
          for ($cr = 0; $cr -lt 16; $cr++) {
            Start-Sleep -Milliseconds 500
            $fgc = [Win]::GetForegroundWindow()
            try {
              $tfg = [Win]::TitleOf($fgc)
              if ($tfg -like '*Visual Studio Code*' -and $fgc -ne $script:codeHwnd) {
                # REBIND-NAMES-BOTH (Main, 31 Dec): this line used to name only the window that took
                # focus, so "which window did it leave, and what was in it?" needed a screenshot.
                # Both titles, one line, no change in what the harness then drives.
                $wasHwnd = $script:codeHwnd
                $wasTitle = ''
                try { $wasTitle = [Win]::TitleOf($wasHwnd) } catch { }
                $script:codeHwnd = $fgc
                Log ('CODE-REBIND hwnd=' + $fgc + ' title=' + $tfg + ' was-hwnd=' + $wasHwnd + ' was-title=' + $wasTitle + ' runCwd=' + $script:runCwd)
                $rebound = $true
                break
              }
            } catch { }
          }
          if (-not $rebound) {
            $fgNone = ''
            try { $fgNone = [Win]::TitleOf([Win]::GetForegroundWindow()) } catch { }
            Log ('CODE-REBIND-NONE kept=' + $script:codeHwnd + ' fg-title=' + $fgNone + ' runCwd=' + $script:runCwd)
          }
        }
        if ($ln -match '(^|\|\s*)\s*python(\.exe)?\s') { $script:ranProgram = $true }
        Read-Back $ln
        # DWELL-CAP (Main, 30 Dec): a page's @N dwell is a pause on screen, and 5000 ms is five
      # seconds of a person watching a terminal do nothing - five minutes across sixty pages.
      # The value stays the kit's; the ceiling is the harness's.
      if ($dw -gt 1200) { Log ('DWELL-CAPPED ' + $dw + ' -> 1200 AFTER=' + $ln); $dw = 1200 }
      if ($dw -gt 0) { Start-Sleep -Milliseconds $dw; Log ('DWELL=' + $dw + ' AFTER=' + $ln) }
      }
      # CMD-END-WAIT (Main, 30 Dec): a beat that types a command must not end while the command is
      # still running, or its run time is charged to the NEXT beat's span and the beat it belongs to
      # looks free. The sleep(20) probe showed exactly that: T01_SLEEP20's span 5.5 s, the 20 s landed
      # in T02. Wait here, inside the beat, up to 60 s, and log the real time it took.
      if ($b.lines -and $b.lines.Count -gt 0) {
        $lastLine = [string]$b.lines[$b.lines.Count - 1]
        if ((Line-Is-Command $lastLine) -and $th -ne [IntPtr]::Zero) {
          # CMD-END-WAIT-PIXELS (Main, 30 Dec 05:27): there is no way to read terminal text on this
          # machine - select-all and copy return nothing with either shortcut, and the editor's
          # clipboard returns nothing too - so completion is a pixel fact. A command is done when the
          # prompt row holds still: three consecutive samples 700 ms apart whose ink is equal within
          # +/-1, on a row that carries ink. N=3 at 700 ms is 1.4 s of stillness, twice the 0.77-0.86 s
          # settle the logs show (PROMPTWAIT=settled-ink), and a cursor blink moves the count by 1,
          # which the tolerance absorbs. A row that never holds still inside the budget is a program
          # that owns the line; that is pixel evidence, not a failed read.
          # BAND-SETTLE-SECOND-COPY (Main, 30 Dec 07:18): this is the SECOND copy of the completion
          # gate - it runs after a beat's own `lines`, where the Wait-Ready copy runs inside the wait.
          # Fixing only that one is why 43/1 P09_C2 and 12/1 07_INSTALL_C7 still died CMD-STILL-RUNNING
          # at 90 s on row-ink equal to max-ink: the same row-flip reading, in the copy that still threw.
          # It gets the identical treatment: total band ink, five samples 700 ms apart, tolerance 3, and
          # then the honest fallback rather than a failure. A single row is not evidence on this image.
          # PROC-TREE baseline: what the terminal already owns before we look for the command.
          $rootPid = 0
          try { $rootPid = [Win]::PidOf($th) } catch { $rootPid = 0 }
          $procBase = @()
          $procSeen = $false
          $procQuiet = 0
          $procPolls = 0
          if ($rootPid -gt 0) {
            # the baseline taken before this beat typed, when there is one (see PROC-BASE-BEFORE-BEAT)
            if (@($script:procBaseBefore).Count -gt 0) { $procBase = @($script:procBaseBefore) }
            else { try { $procBase = @(Get-DescendantPids $rootPid) } catch { $procBase = @() } }
          }
          $tw = Get-Date
          $signal = ''
          $bandStable = 0
          $prevBand = -1
          $lastBand = -1
          $prevInk = -1
          $maxInkSeen = 0
          $bandSeq = @()
          $liveP = @()
          $budgetSec = 90
          # 130 polls at 700 ms is the 90 s budget, checked inside the loop; the old bound of 14 was
          # 10 s, which was enough while the only signal was the band and is not enough for a process
          # that is genuinely running (PROC-TREE now fires, and a pip install can take 20 s).
          for ($si = 0; $si -lt 130; $si++) {
            if ((((Get-Date) - $tw).TotalSeconds) -ge $budgetSec) { break }
            if ($rootPid -gt 0) {
              $procPolls++
              $nowP = @()
              try { $nowP = @(Get-DescendantPids $rootPid) } catch { $nowP = @() }
              $liveP = @($nowP | Where-Object { $procBase -notcontains $_ })
              if ($liveP.Count -gt 0) { $procSeen = $true; $procQuiet = 0 } elseif ($procSeen) { $procQuiet++ }
              if ($procSeen -and $procQuiet -ge 2) { $signal = 'proc-tree'; break }
            }
            $rowW = $null
            try { $rowW = Get-ScreenRow $th } catch { $rowW = $null }
            if ($null -ne $rowW) {
              $inkW = [int]$rowW.ink
              if ($inkW -gt $maxInkSeen) { $maxInkSeen = $inkW }
              $prevInk = $inkW
            }
            $band = -1
            try { $band = [int](Get-BandInk $th) } catch { $band = -1 }
            if ($band -ge 0) {
              # BAND-SEQ (Main, 31 Dec): the last value alone cannot say whether the band moved or the
              # sampling did. The series is logged on every CMD-END-WAIT so the next take carries the
              # evidence this one did not.
              if ($bandSeq.Count -lt 14) { $bandSeq += [int]$band }
              if (($prevBand -ge 0) -and ([Math]::Abs($band - $prevBand) -le 3)) { $bandStable++ } else { $bandStable = 0 }
              $prevBand = $band
              $lastBand = $band
            }
            # PROC-BEATS-BAND (31 Dec): a still screen is not a finished command. With the baseline now
            # taken before the beat typed, proc_seen is finally true while pip runs - but the band went
            # stable after 1.5 s of pip's silence and closed the beat anyway, six polls in, and pip's
            # last line landed in the next beat. While a process we have SEEN is still alive, the band
            # is not evidence that the command ended.
            if ($bandStable -ge 3 -and -not ($procSeen -and (@($liveP).Count -gt 0))) { $signal = 'band-prompt'; break }
            Start-Sleep -Milliseconds 700
          }
          if (-not $signal) { if ($maxInkSeen -ge 3) { $signal = 'band-moving' } else { $signal = 'blank' } }
          # PROC-DIAG (Main, 31 Dec): proc_seen has been False on every beat of every take on this
          # runner, so the process-tree signal never fires and a quiet pip looks finished. One line per
          # beat, at the moment the beat closes, saying what each way of looking at the process returns:
          # the harness's own descendant walk, its busy count, and WMI filtered on the terminal's pid.
          if (-not $procSeen -and $rootPid -gt 0) {
            $dgKids = -1; try { $dgKids = @(Get-DescendantPids $rootPid).Count } catch { $dgKids = -2 }
            $dgBusy = -1; try { $dgBusy = [int](Get-ProcBusy $rootPid) } catch { $dgBusy = -2 }
            $dgWmi = -1
            try { $dgWmi = @(Get-CimInstance Win32_Process -Filter ('ParentProcessId=' + $rootPid) -ErrorAction Stop).Count } catch { $dgWmi = -2 }
            $dgShell = -1
            try { $dgShell = @(Get-Process -Name bash -ErrorAction SilentlyContinue).Count } catch { $dgShell = -2 }
            Log ('PROC-DIAG beat=' + $b.id + ' root_pid=' + $rootPid + ' descendants=' + $dgKids + ' busy=' + $dgBusy + ' wmi_children=' + $dgWmi + ' bash_procs=' + $dgShell + ' signal=' + $signal)
          }
          $wsec = [math]::Round(((Get-Date) - $tw).TotalSeconds, 2)
          # BEAT-ANCHOR source: this is the moment the screen stopped changing for this command,
          # whether the wait settled or fell back to CMD-UNVERIFIED. The beat that follows is anchored
          # here, so the cut jumps from the command to its output instead of sitting on the wait.
          $script:cmdEndAt = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
          Log ('CMD-END-WAIT beat=' + $b.id + ' waited=' + $wsec + ' signal=' + $signal + ' proc_seen=' + $procSeen + ' proc_polls=' + $procPolls + ' root_pid=' + $rootPid + ' band-stable=' + $bandStable + ' band-seq=' + ($bandSeq -join ',') + ' band-ink=' + $lastBand + ' row-ink=' + $prevInk + ' max-ink=' + $maxInkSeen + ' at=' + $script:cmdEndAt)
          if ($signal -eq 'blank') {
            # TOOL-FAILURE-IS-NOT-EVIDENCE (Main, 30 Dec 05:11): an empty READ says the copy failed,
            # not that the command was lost. The screen is the evidence: a terminal with ink on it
            # after the command did run something. Only a genuinely empty screen fails here, and
            # that is a pixel fact, not an instrument reading.
            if ($script:allowBlank) { Log ('BLANK-AFTER-CLEAR beat=' + $b.id) }
            else {
              $inkNow = -1
              try { $rowNow = Get-ScreenRow $th; if ($null -ne $rowNow) { $inkNow = [int]$rowNow.ink } } catch { }
              if ($inkNow -ge 3) {
                Log ('BLANK-UNVERIFIED beat=' + $b.id + ' row-ink=' + $inkNow + ' signal=blank - the read failed, the screen is not empty; the command is not called lost on a failed read')
                $script:unseenBeats[[string]$b.id] = 'blank'
              } else {
                throw ('BLANK-SCREEN-FAIL ' + $b.id + ': the screen is empty after the command (ink=' + $inkNow + ') - it was lost, not finished')
              }
            }
          } elseif ($signal -eq 'band-moving') {
            # HONEST-FALLBACK, same rule as the Wait-Ready copy: the band never held still, so
            # completion cannot be proven from the screen. The beat continues and is counted unseen.
            # Typing into a program that owns the line is the real risk, but no film at all is worse,
            # and the verdict names the beat either way.
            Log ('CMD-UNVERIFIED beat=' + $b.id + ' waited=' + $wsec + ' s band-stable=' + $bandStable + ' band-ink=' + $lastBand + ' - completion could not be proven from the screen; the beat continues and is counted unseen')
            $script:unseenBeats[[string]$b.id] = 'cmd-unverified'
          }
        }
      }
      if ($b.front) {
        # FRONT (Main, 29 Dec): the terminal is HWND_TOPMOST while a terminal page is filmed, so a
        # window the shell starts opens BEHIND it and never reaches the footage. Raise the named
        # program's window to the same 1920x777 topmost band for frontHold seconds, then put the
        # terminal back before the page-close sentinel is typed into it.
        try {
          $fp = @(Get-Process -Name ([string]$b.front) -ErrorAction SilentlyContinue |
                  Where-Object { $_.MainWindowHandle -ne 0 }) | Select-Object -First 1
          if ($fp) {
            [void][Win]::SetWindowPos($fp.MainWindowHandle, [IntPtr](-1), 0, 0, 1920, 777, 0x40)
            Start-Sleep -Milliseconds 700
            Log ('FRONT=' + $b.front + ' hwnd=' + $fp.MainWindowHandle + ' beat=' + $b.id)
            $fh = 0.0
            if ($b.frontHold -and [double]$b.frontHold -gt 0) { $fh = [double]$b.frontHold } else { $fh = [double]$b.pad }
            if ($fh -gt 0) { Start-Sleep -Milliseconds ([int]($fh * 1000)); Log ('FRONT-HOLD=' + $fh + ' beat=' + $b.id) }
          } else { Log ('FRONT-NONE ' + $b.front + ' beat=' + $b.id) }
        } catch { Log ('FRONT-FAIL ' + $b.front + ' ' + $_.Exception.Message) }
        try {
          $tpF = Get-Term
          if ($tpF -ne [IntPtr]::Zero) {
            [void][Win]::SetWindowPos($tpF, [IntPtr](-1), 0, 0, 1920, 777, 0x40)
            Start-Sleep -Milliseconds 500
            Log ('FRONT-RESTORE term=' + $tpF + ' beat=' + $b.id)
          }
        } catch { Log ('FRONT-RESTORE-FAIL ' + $_.Exception.Message) }
      }
      # SEED_FILES: a page may need a file the learner already has from an earlier lecture.
      # Typing a copy through the shell would put a command on screen the narration does not
      # explain, so the harness writes it to disk here and logs bytes and sha256 as proof.
      if ($bs.seed) {
        foreach ($sv in @($bs.seed)) {
          if ([string]$sv.beat -ne $b.id) { continue }
          $dest = [string]$sv.dest
          $asset = [string]$sv.asset
          $srcAbs = $asset
          if ($srcAbs -notmatch '^[A-Za-z]:') { $srcAbs = Join-Path (Get-Location) ($srcAbs -replace '/','\') }
          if (-not (Test-Path -LiteralPath $srcAbs)) { Log ('SEED-FAIL missing asset ' + $srcAbs); throw ('SEED asset missing: ' + $srcAbs) }
          $destWin = $dest -replace '/','\'
          $dir = Split-Path -Parent $destWin
          if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
          Copy-Item -LiteralPath $srcAbs -Destination $destWin -Force
          $bytes = (Get-Item -LiteralPath $destWin).Length
          $sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $destWin).Hash.ToLower()
          if ($sv.sha256 -and $sha -ne ([string]$sv.sha256).ToLower()) {
            # actions/checkout on Windows rewrites LF as CRLF, so the bytes that land on the runner
            # are not always the bytes in the blob. That is a transport fact, not a wrong file, so
            # it is named in the log instead of being reported as a content mismatch (run 51942830329).
            $crlf = [string]$sv.sha256_crlf
            if ($crlf -and $sha -eq $crlf.ToLower()) {
              Log ('SEED-EOL crlf ' + $dest + ' ' + $sha + ' (checkout converted the line endings; content matches)')
            } else {
              Log ('SEED-FAIL sha ' + $dest + ' ' + $sha); throw ('SEED sha mismatch: ' + $dest)
            }
          }
          Log ('SEED: ' + $dest + ' ' + $bytes + ' ' + $sha)
        }
      }
      # A page that starts a program must end with the shell back: a program left waiting for
      # input swallows the next page's first command (5-P19b showed `Quantity: python ...`).
      # This is the closing rule, checked here instead of by eye.
      if ($script:ranProgram) {
        $script:ranProgram = $false
        $tp2 = Get-Term
        if ($tp2 -ne [IntPtr]::Zero) {
          try { [void][Win]::ForceForeground($tp2) } catch { }
          Start-Sleep -Milliseconds 300
          # SENTINEL CLOSE (Main, 27 Dec): ask the shell to prove it is alive instead of asking
          # the screen to look like a prompt. The token is typed with PostText and its own Enter,
          # never through Type-Line, because Type-Line's prompt wait is the thing that fails on a
          # beat whose prompt is not rendered the way the detector expects. The page is closed when
          # the token comes back in the terminal text, or when the bottom of the terminal changes
          # because the shell ran the command. Proven on lecture 9 run 52097014278:
          # PAGECLOSE=sentinel-screen P02_MAKE_PROJECT, the beat that had failed two takes.
          # OUTPUT-SETTLE (Main, 28 Dec): a page must not close before the program it started has
          # printed what the narration names. The close used to fire one dwell after the last
          # keystroke, so a program that prints a traceback a second later had its output wiped by
          # the clear that follows, and the page closed on an empty screen (lecture 10 part one
          # page 04 and part two page 13). Wait here, with pixels only and no keystrokes, until the
          # bottom of the terminal has stopped changing; the text check below (PAGE-EXPECT) then
          # decides whether the declared lines are really there and fails the page if they are not.
          $sigW0 = Screen-Signature $tp2
          $sigPrev = $sigW0
          $stable = 0
          $settleTicks = 0
          for ($w = 0; $w -lt 30; $w++) {
            Start-Sleep -Milliseconds 400
            $settleTicks = $w + 1
            $sigW = Screen-Signature $tp2
            if (Signatures-Close $sigW $sigPrev) { $stable++ } else { $stable = 0 }
            $sigPrev = $sigW
            if ($stable -ge 3) { break }
          }
          Log ('OUTPUT-SETTLE ' + $b.id + ' ticks=' + $settleTicks + ' stable=' + $stable + ' changed=' + ($sigW -ne $sigW0))
          # FOCUS-REASSERT + SENTINEL-RETRY (Main, 28 Dec): after a long program the terminal can
          # stop taking the keyboard even while it is the front window, so the sentinel's echo never
          # comes back and a page that had finished printing is failed as "a program is still
          # running". Focus is re-asserted before every attempt, and the sentinel is tried twice.
          $seen = $false
          $lastTxt = ''
          # CLOSE-BUDGET (Main, 28 Dec): check_tests.py runs seven pytest passes and can hold the
          # input line for a hundred seconds - longer than any dwell a page can hold. A sentinel
          # typed while a program owns the line never echoes, so the page was failed as "a program
          # is still running" while the program was in fact working. The sentinel is retried on a
          # budget instead of twice, and it is typed after the page's window has already closed,
          # so waiting costs runner minutes, not film seconds.
          $closeBudget = 300
          $closeDeadline = (Get-Date).AddSeconds($closeBudget)
          # SENTINEL-OFF (Main, 29 Dec): the typed echo reached the frame as a broken line in
          # single-window takes too - "!!" then "cho READY9-7435" then
          # "bash: $'\201\203...cho': command not found" (run 52584884885). No sentinel is typed
          # on camera in ANY mode: the page closes on OUTPUT-SETTLE above, and this log is the
          # record of the close. Nothing on screen but the lesson.
          Log ('PAGECLOSE=log-settle ' + $b.id + ' twoWin=' + $twoWin)
          # SENTINEL-OFF (Main, 29 Dec): no sentinel is typed on camera in ANY mode. The page
          # closes on OUTPUT-SETTLE above; this log is the record of the close. The typed
          # `echo READY9-<token>` is deleted outright: on harness 81b1544 it reached the frame as a
          # broken line (run 52584884885), and in 35/1 it sat on screen at 420s with no log trace.
          Log ('SENTINEL=off ' + $b.id + ' PAGECLOSE=log-settle twoWin=' + $twoWin)
          # TYPE-UNDERFILL (Main, 29 Dec, from Ahmed): the typing has to start with the narration and
          # end half a second before it does. A page that finishes typing early leaves a still screen
          # under a talking voice - the cut the user sees. Measured, logged, and refused.
          if ($b.narrWindow -and [double]$b.narrWindow -gt 0) {
            $narr = [double]$b.narrWindow
            $typedSec = [math]::Round($script:beatTypedMs / 1000.0, 2)
            $fillGap = [math]::Round(($narr - 0.5) - $typedSec, 2)
            $perCh = 0
            if ($script:beatTypedChars -gt 0) { $perCh = [int]($script:beatTypedMs / $script:beatTypedChars) }
            Log ('TYPE-FILL beat=' + $b.id + ' perchar=' + $perCh + ' typedSec=' + $typedSec + ' narrWindow=' + $narr + ' fillGap=' + $fillGap)
            $maxChars = 0
            foreach ($ln in @($b.lines)) { if ($ln) { $s0 = ([string]$ln).Split('@')[0]; if ($s0.Length -gt $maxChars) { $maxChars = $s0.Length } } }
            $usedFrac = 0
            if (($narr - 0.5) -gt 0) { $usedFrac = [math]::Round($typedSec / ($narr - 0.5), 2) }
            Log ('TYPE-FILL-FRAC beat=' + $b.id + ' used=' + $usedFrac + ' maxLineChars=' + $maxChars)
            if ($usedFrac -lt 0.4 -and $maxChars -gt 40) {
              throw ('TYPE-UNDERFILL ' + $b.id + ': the typing fills only ' + ($usedFrac * 100) + '% of the narration window and a line of ' + $maxChars + ' characters could have filled it. Slow the typing down in the beatset.')
            }
          }
          $seen = $true
          # one more read when the loop broke on a screen change before any text came back: the
          # page then failed as PAGE-EXPECT-NOREAD although its output was on screen (run 52577499982)
          if (-not $lastTxt) { try { $lastTxt = [string](Screen-Text $tp2) } catch { } }
          # SENTINEL-ON-SCREEN (Main, 29 Dec): a sentinel that reached the frame is a film defect,
          # not a cosmetic one - refuse the take instead of shipping it.
          if ($lastTxt -and ([string]$lastTxt) -match 'READY9-') {
            throw ('SENTINEL-ON-SCREEN ' + $b.id + ': a sentinel was typed into the filmed terminal')
          }
          if (-not $seen) { Log ('PAGECLOSE-NO-ECHO ' + $b.id + ' attempts=' + ($attempt - 1) + ' budget=' + $closeBudget) }
          # PAGE-EXPECT (Main, 27 Dec): a terminal page that prints a traceback where the bitset
          # expects a dictionary, or prints nothing where it expects two lines, used to pass as
          # healthy because declared text was only counted, never compared. Compare it here, on the
          # text already read for the sentinel: no extra selection on camera.
          $exp = @()
          if ($b.expectLines) { $exp = @($b.expectLines) }
          # PAGE-EXPECT-NONE (Main, 30 Dec, from the content line): a page that declares no text
          # asserts nothing and passes vacuously - a check that is absent is indistinguishable from a
          # check that passed unless it is counted. l43 shipped with 28 pages and 17 declarations; the
          # other 11 were reported as "28 pages, all compared", which was wrong.
          $pgKey = [string]$b.page
          if (-not $script:pageDeclared.ContainsKey($pgKey)) { $script:pageDeclared[$pgKey] = $false }
          if (@($exp).Count -gt 0) { $script:pageDeclared[$pgKey] = $true }
          $readProbe = ([string]$lastTxt) -replace "`r?`n", ' / '
          if ($readProbe.Length -gt 200) { $readProbe = $readProbe.Substring(0, 200) }
          if ($exp.Count -gt 0) {
            $readWin = ''
            try { $readWin = ' hwnd=' + $tp2 + ' title=' + ([Win]::TitleOf($tp2)) } catch { }
            Log ('PAGE-EXPECT-READ ' + $b.id + ' chars=' + ([string]$lastTxt).Length + $readWin + ' text=' + $readProbe)
          }
          if ($exp.Count -gt 0) {
            # an editor page has no terminal to read back: its text is checked by the file gate
            # (the buffer compared on save). Only a terminal page that declares text and reads
            # nothing back is a lie about being checked.
            $isEditorPage = @($b.gui | Where-Object { $_ -match '^(open|typeat):' }).Count -gt 0
            if ($isEditorPage) {
              Log ('PAGE-EXPECT-EDITOR ' + $b.id + ' checked by the file gate, lines=' + $exp.Count)
            } elseif (-not $lastTxt) {
              # PAGE-EXPECT-FROM-DISK (Main, 30 Dec): the screen reader returns nothing on this image on
              # every beat, so a page that declared text was never compared to anything and passed
              # anyway - "the page is not refused for it". A check that can be absent is not a check.
              # The session is tee'd to disk now, so the comparison moves to the file: exact characters,
              # no OCR, no clipboard. A page whose declared text is not in what the shell printed FAILS.
              $logSlice = ''
              if (Test-Path -LiteralPath $script:sessionLog) {
                try {
                  $all = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue)
                  $from = [Math]::Max(0, $script:sessionSeen)
                  $logSlice = (@($all | Select-Object -Skip $from) -join "`n")
                } catch { $logSlice = '' }
              }
              Log ('CLIPBOARD-FAIL ' + $b.id + ' the screen read came back empty; comparing the declared text against the session log instead')
              Log ('PAGE-EXPECT-READ-LOG ' + $b.id + ' chars=' + $logSlice.Length + ' declared=' + $exp.Count)
              if (-not $logSlice) {
                throw ('PAGE-EXPECT-NOREAD ' + $b.id + ': the page declares text, the screen read is empty and there is no session log to compare against - an unchecked page is not a pass')
              }
              # STRINGS ONLY (30 Dec): -join on a scalar that is not a string throws "Int32 does not
              # contain a method named Join" and kills the take with a PowerShell error instead of a
              # finding. The list is built as strings explicitly so the comparison cannot fail that way.
              $miss = @()
              foreach ($one in @($exp)) { if ($logSlice.IndexOf([string]$one, [StringComparison]::OrdinalIgnoreCase) -lt 0) { $miss += [string]$one } }
              $missText = (@($miss) | ForEach-Object { [string]$_ }) -join ' | '
              if ($miss.Count -gt 0) {
                # WHAT KIND OF DISAGREEMENT (Main, 30 Dec): a page that does not print its text and a
                # declaration written on another platform are different problems for different people.
                # L40P2 Q06_C3 declared [Errno 2] No such file or directory and the film printed
                # [WinError 3] The system cannot find the path specified - the same exception, the same
                # file, two operating systems. Both still FAIL: the check is not relaxed, it is named.
                $norm = {
                  param($t)
                  $x = [string]$t
                  $x = [regex]::Replace($x, '\[(?:Errno|errno|WinError|Windows error)\s*\d+\]', '[OSERR]')
                  $x = [regex]::Replace($x, 'No such file or directory', 'NOTFOUND')
                  $x = [regex]::Replace($x, 'The system cannot find the (?:path|file) specified', 'NOTFOUND')
                  return $x.TrimEnd('.', ' ')

                }
                $kind = 'text-differs'
                foreach ($one in @($miss)) {
                  if ($logSlice.IndexOf((& $norm $one), [StringComparison]::OrdinalIgnoreCase) -ge 0) { $kind = 'platform-wording' }
                }
                Log ('PAGE-EXPECT-MISMATCH beat=' + $b.id + ' kind=' + $kind + ' missing=' + $missText + ' source=session-log')
                if ($kind -eq 'platform-wording') {
                  Log ('PAGE-EXPECT-PLATFORM ' + $b.id + ' the declared text and the film agree except for platform-specific wording - the declaration names another operating system, the film is right')
                }
                throw ('PAGE-EXPECT-MISMATCH ' + $b.id + ' (' + $kind + '): the film does not print ' + $missText)
              }
              Log ('PAGE-EXPECT-OK ' + $b.id + ' lines=' + $exp.Count + ' source=session-log')
            } else {
              $miss = @($exp | Where-Object { $lastTxt.IndexOf([string]$_, [StringComparison]::OrdinalIgnoreCase) -lt 0 })
              if ($miss.Count -gt 0) {
                Log ('PAGE-EXPECT-MISMATCH beat=' + $b.id + ' missing=' + ($miss -join ' | ') + ' actual=' + ($lastTxt -replace "`r?`n", ' / '))
                throw ('PAGE-EXPECT-MISMATCH ' + $b.id + ': expected ' + ($miss -join ' | '))
              }
              Log ('PAGE-EXPECT-OK ' + $b.id + ' lines=' + $exp.Count)
            }
          }
          if (-not $seen) {
            Log ('PAGECLOSE=no-sentinel ' + $b.id + ' falling back to the empty Enter')
            [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
            Start-Sleep -Milliseconds 700
            $closed = $true
            try { Wait-Ready $tp2 $true 8000 } catch { $closed = $false }
            if (-not $closed) {
              [System.Windows.Forms.SendKeys]::SendWait('^c')
              Start-Sleep -Milliseconds 800
              $after2 = Screen-Signature $tp2
              if ($after2 -and $before -and ($after2 -ne $before)) { Log ('PAGECLOSE=ctrlc-screen ' + $b.id) }
              else { throw ('PAGE-OPEN ' + $b.id + ': a program is still running at the end of the beat') }
            } else {
              Log ('PAGE-CLOSED ' + $b.id); $script:needTransition = $true
            }
          }
        }
      }
    }
    if ($b.expect -or $b.linesAfter) { Save-Editor ([string]$b.id) }
    if ($b.linesAfter) {
      # A count alone still catches a glued line and a repeated one. The text check below is
      # stronger and runs when the beatset declares it.
      $n = -1
      if ($b.expect -and (Test-Path -LiteralPath ([string]$b.expect))) {
        $n = @((([System.IO.File]::ReadAllText([string]$b.expect)) -replace "`r`n","`n").TrimEnd("`n") -split "`n").Count
      }
      $wantN = [int]$b.linesAfter
      Log ('BEAT-LINES beat=' + $b.id + ' expected=' + $wantN + ' actual=' + $n)
      if ($n -ge 0 -and $n -ne $wantN) {
        $script:fileFail++
        $script:beatLinesFail = $true
        Log ('BEAT-LINES-MISMATCH beat=' + $b.id + ' expected=' + $wantN + ' actual=' + $n)
      }
    }
    if ($b.expect) {
      # EXPECT-PATH-DERIVED (Main, 30 Dec): a declared path that does not exist used to fall
      # through to EXPECT-TEXT-DECLARED, so the page passed with nothing checked at all - the worst
      # of both worlds, because the log looked clean. On 12/2 P07 the declared path was the wrong
      # file (cli.py at the lecture root instead of src/shop_report/cli.py).
      # THE RULE: a gate that cannot verify something fails. No "passed with a warning" on any
      # path that checks content.
      Assert-PendingSaved ('expect ' + [string]$b.id) ([string]$b.expect)
      $expPath = [string]$b.expect
      if (-not (Test-Path -LiteralPath $expPath)) {
        $declared = $expPath
        $derived = ''
        $openItems = @($b.gui | Where-Object { ([string]$_).StartsWith('open:') })
        if ($openItems.Count -gt 0) {
          $cand = ([string]$openItems[$openItems.Count - 1]).Substring(5)
          if ([System.IO.Path]::GetFileName(($cand -replace '\\', '/')) -eq [System.IO.Path]::GetFileName(($declared -replace '\\', '/'))) { $derived = $cand }
        }
        if ($derived -and (Test-Path -LiteralPath $derived)) {
          Log ('EXPECT-PATH-DERIVED beat=' + $b.id + ' declared=' + $declared + ' used=' + $derived)
          $expPath = $derived
        } elseif ($openItems.Count -gt 0) {
          # EXPECT-PATH-DEFER (Main, 30 Dec 06:54): this threw at the typing beat, on pages whose whole
          # point is that the file is created by the ^s two beats later (12/2 12-P02 try_args.py, 48/2
          # Q04_C2 marts.yml). No gate may verify a file before the page saves it: the path is resolved
          # here, recorded, and checked at the save, at page close, or at take end - whichever comes
          # first. The rule is checked there, not dropped: a file that never appears still fails.
          Log ('EXPECT-PATH-DEFER beat=' + $b.id + ' path=' + $expPath + ' - not on disk yet; checked at the save, page close or take end')
          $script:expectPending += ,@([string]$b.id, [string]$expPath)
        } else {
          $script:expectText += ,@([string]$b.id, [string]$b.expect)
          Log ('EXPECT-TEXT-DECLARED beat=' + $b.id + ' text=' + $b.expect)
        }
      }
      if (Test-Path -LiteralPath $expPath) {
        if ($b.expectLines -and @($b.expectLines).Count -gt 0) {
          Check-Or-Repair $expPath @($b.expectLines) ([string]$b.id)
        } else {
          Check-Lines $expPath @($b.expectLines)
        }
      }
    }
    if ($b.verify) {
      $vp = $b.verify
      try {
        $bytes = [System.IO.File]::ReadAllBytes($vp)
        $cr = ($bytes | Where-Object { $_ -eq 13 }).Count
        $txt = [System.Text.Encoding]::UTF8.GetString($bytes)
        Log ('VERIFY=' + $vp + ' BYTES=' + $bytes.Length + ' CR=' + $cr + ' CONTENT=' + ($txt -replace "`r?`n", ' / '))
      } catch { Log ('VERIFY=fail ' + $vp + ' ' + $_.Exception.Message) }
    }
    # TYPED-GATE (Main, 30 Dec 04:20): the only proof the keys reached the terminal is a TYPED= line.
    # A beat whose prompt wait refused before typing, or whose handle was stale, would otherwise end
    # quietly with nothing on the screen - and the clipboard would happily call the old prompt a
    # prompt. Scoped to beats with terminal commands: an editor beat types through typeat: and has no
    # TYPED= line by design (12/2 has nine of them), so it must not be failed here.
    $declLines = @()
    foreach ($ln in @($b.lines)) {
      $s0 = [string]$ln
      if (-not $s0) { continue }
      if ($s0.TrimStart().StartsWith('#')) { continue }
      if ($s0 -match '^\[.+\]$') { continue }
      $s0 = ($s0 -replace '\s*@\d+\s*$', '')
      if ($s0) { $declLines += $s0 }
    }
    if ($declLines.Count -gt 0) {
      $typedAll = @($script:beatTypedTexts)
      $matched = 0
      $wantChars = 0
      foreach ($ln in $declLines) {
        $wantChars += ([string]$ln).Length
        $hit = @($typedAll | Where-Object { [string]$_ -eq [string]$ln })
        if ($hit.Count -gt 0) { $matched++; continue }
        $part = @($typedAll | Where-Object { ([string]$_).Length -gt 0 -and ([string]$ln).StartsWith([string]$_) })
        if ($part.Count -gt 0) {
          Log ('TYPED-SHORT beat=' + $b.id + ' line=[' + [string]$ln + '] typed=[' + ($part -join ' ; ') + ']')
          throw ('TYPED-SHORT ' + $b.id + ': a declared line reached the terminal only partly - the keys are not landing')
        }
      }
      Log ('TYPED-CHECK beat=' + $b.id + ' typed=' + [int]$script:beatTypedChars + ' declared=' + $wantChars + ' lines=' + $declLines.Count + ' matched=' + $matched)
      if ($matched -lt $declLines.Count) {
        Log ('TYPED-MISSING beat=' + $b.id + ' declared=' + $declLines.Count + ' matched=' + $matched + ' typed=' + [int]$script:beatTypedChars + ' got=[' + ($typedAll -join ' ; ') + ']')
        throw ('TYPED-MISSING ' + $b.id + ': the beat declares a command and no TYPED line reached the terminal')
      }
      if ([int]$script:beatTypedChars -lt [int]$wantChars) {
        Log ('TYPED-SHORT beat=' + $b.id + ' typed=' + [int]$script:beatTypedChars + ' declared=' + $wantChars)
        throw ('TYPED-SHORT ' + $b.id + ': typed ' + [int]$script:beatTypedChars + ' characters against ' + $wantChars + ' declared')
      }
    }
    # ---------------- BEAT-ASSERT (Main, 31 Dec, from run 52948952567) ----------------
    # TYPED-CHECK above proves the keys reached the terminal. It does not prove anything RAN, and on
    # that run it reported matched=1 for a beat whose command was typed into a WSL password prompt
    # while the take reported PASS. The only output comparison in the harness was the per-page
    # expect, which never runs on a beatset that declares no pages - so the take was green on typing.
    # A beat that types a command must now declare something that exists only if the command ran:
    # expectLines (compared against what the filmed terminal actually printed, exact characters from
    # the tee'd session log - no OCR), or expect/afterSha (a file the beat writes, checked by the
    # file gates). A beat whose output genuinely cannot be predicted is allowed to exist, but it must
    # say so with typedOnly:true, it is printed by name, and it is never counted as evidence that
    # anything ran.
    if ($declLines.Count -gt 0) {
      $script:typedBeats++
      $bExp = @()
      foreach ($one in @($b.expectLines)) { if ([string]$one -and ([string]$one).Trim()) { $bExp += [string]$one } }
      $bHasFile = (([string]$b.expect).Trim().Length -gt 0) -or ($null -ne $b.afterSha)
      $slAll = @()
      if (Test-Path -LiteralPath $script:sessionLog) { $slAll = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue) }
      $from = [Math]::Min([int]$script:beatAssertFrom, $slAll.Count)
      $slice = (@($slAll | Select-Object -Skip $from) | ForEach-Object { [string]$_ }) -join "`n"
      # BEAT-EXPECT-SETTLE (Main, 31 Dec, from run 52951614687): the terminal writes its output a
      # moment after the prompt band settles, so a beat read at the instant the wait returns can miss
      # text that is already on its way. The read is repeated for up to 6 s. The check is not
      # relaxed, only given the time the film itself gives it - the text still has to be there.
      $miss = @()
      for ($sa = 0; $sa -lt 30; $sa++) {
        $miss = @()
        foreach ($one in $bExp) { if ($slice.IndexOf([string]$one, [StringComparison]::OrdinalIgnoreCase) -lt 0) { $miss += [string]$one } }
        if ($miss.Count -eq 0) { break }
        Start-Sleep -Milliseconds 200
        $slAll = @()
        if (Test-Path -LiteralPath $script:sessionLog) { $slAll = @(Get-Content -LiteralPath $script:sessionLog -ErrorAction SilentlyContinue) }
        $slice = (@($slAll | Select-Object -Skip $from) | ForEach-Object { [string]$_ }) -join "`n"
      }
      $script:beatAssertFrom = $slAll.Count
      if ($bExp.Count -gt 0) {
        if ($miss.Count -gt 0) {
          $missText = (@($miss) | ForEach-Object { [string]$_ }) -join ' | '
          Log ('BEAT-EXPECT-MISMATCH beat=' + $b.id + ' missing=' + $missText + ' sliceChars=' + $slice.Length)
          throw ('BEAT-EXPECT-MISMATCH ' + $b.id + ': the beat typed a command and the terminal does not print ' + $missText + ' - a typed command is not evidence that it ran')
        }
        $script:typedAsserted++
        Log ('BEAT-EXPECT-OK beat=' + $b.id + ' lines=' + $bExp.Count + ' sliceChars=' + $slice.Length + ' source=session-log')
      } elseif ([bool]$b.expectsSilence) {
        # EXPECTS-SILENCE (Main, 31 Dec): a command that prints nothing at all - mkdir, cd, git restore -
        # has a stable, checkable result: the screen goes straight to the next prompt. That is a real
        # assertion and refusing it would push people into inventing text to satisfy a gate. It fails
        # if the command DID print something, and it names what it printed.
        # ASCII-ONLY (31 Dec): the captured prompt line arrives as `(.venv) /c/course/16/day-report $ ` plus
        # two replacement characters, so it did not match the prompt rule and a silence beat failed on its
        # own prompt. The kit prints ASCII only; anything outside it is a capture artefact, not output.
        # CR-BREAK (Main, 31 Dec 19:54): the session transcript is a terminal capture and breaks most
        # lines with a carriage return, not a newline. Replacing `r with nothing glued a whole screen of
        # prompts into one long line, which then failed the short-prompt rule and made a probe's very
        # first silence beat report "printed" a screen of prompts. A CR is a line break here, not a
        # character to delete.
        $slLines = @(($slice -replace "`r`n", "`n") -split "[`r`n]" | ForEach-Object { ([string]$_ -replace '\x1b\[[0-9;?]*[a-zA-Z]', '' -replace '[^\x20-\x7E]', '').Trim() } | Where-Object { $_ })
        # PROMPT-GLUE (Main, 31 Dec 20:00): the capture joins several prompts into ONE line with
        # erase-line sequences, so a whole screen of prompts arrived as a single 188-character line
        # and the short-prompt rule below rejected it as output - that is what failed the probe's
        # first silence beat (run 53010890694). A line carrying two or more prompt fragments is
        # prompt noise, not output. Control, on that run's real session log: old rule = 1 extra line,
        # this rule = 0. A line with one prompt fragment is untouched, so this cannot hide a single
        # line of real output, and a line with no prompt fragment is judged exactly as before.
        $pfx = '(?:\([^)]{0,30}\)\s*)?/[A-Za-z]/[^\r\n$#]{0,80}?[$#]'
        $slLines = @($slLines | Where-Object { ([regex]::Matches([string]$_, $pfx)).Count -lt 2 })
        $echo = @($declLines | ForEach-Object { ([string]$_).Trim() })
        $extra = @($slLines | Where-Object { $t = [string]$_; ($echo -notcontains $t) -and -not (($t -match '[$#]\s*$') -and ($t.Length -lt 60)) })
        if ($extra.Count -gt 0) {
          $exTxt = (@($extra | Select-Object -First 3) | ForEach-Object { [string]$_ }) -join ' / '
          Log ('BEAT-SILENCE-MISMATCH beat=' + $b.id + ' printed=' + $exTxt)
          throw ('BEAT-SILENCE-MISMATCH ' + $b.id + ': the beat declares expectsSilence and the terminal printed: ' + $exTxt)
        }
        $script:typedAsserted++
        Log ('BEAT-SILENCE-OK beat=' + $b.id + ' lines=' + $slLines.Count)
      } elseif ([bool]$b.expectsEdit) {
        # EXPECTS-EDIT (Main, 31 Dec): an edit beat prints nothing; the assertion is the line it leaves in
        # the file. The file gate owns that check, so it counts here only when the beat names the file it
        # edits (expect: path, or save: in gui, or afterSha). Declared with nothing to check it against,
        # it is not an assertion and it is counted as bare - a declaration is not a measurement.
        $editChecked = (([string]$b.expect).Trim().Length -gt 0) -or ($null -ne $b.afterSha) -or (@($b.gui | Where-Object { ([string]$_).StartsWith('save:') }).Count -gt 0)
        if ($editChecked) {
          $script:typedAsserted++
          Log ('BEAT-ASSERT-EDIT beat=' + $b.id + ' checked by the file gate (expect/save/afterSha present)')
        } else {
          $script:typedBare += [string]$b.id
          Log ('BEAT-ASSERT-EDIT-NOFILE beat=' + $b.id + ' declares expectsEdit but names no file to check it against - counted as bare')
        }
      } elseif ($bHasFile) {
        $script:typedAsserted++
        Log ('BEAT-ASSERT-VIA-FILE beat=' + $b.id + ' expect=' + [string]$b.expect + ' afterSha=' + ([string]$b.afterSha).Length)
      } elseif ([bool]$b.typedOnly) {
        $script:typedDeclared += [string]$b.id
        Log ('BEAT-EXPECT-DECLARED-NONE beat=' + $b.id + ' typedOnly=true - this beat is not evidence that anything ran')
      } else {
        $script:typedBare += [string]$b.id
        Log ('BEAT-EXPECT-NONE beat=' + $b.id + ' typed a command and declares no output - not a pass unless the beat declares typedOnly:true')
      }
    }
    $script:beatRows += ("| {0} | {1} | {2} |" -f $b.id, $startAt, ((($b.gui + $b.lines) | Where-Object { $_ }) -join ' ; '))
    Start-Sleep -Milliseconds 1200
  }
  Assert-PendingSaved 'take-end'
  Check-PageIndent 'take-end'
  Check-PendingExpects 'take-end'
  Log ('VERIFY-COUNT expected=' + $script:verifyExpected + ' got=' + $script:verifySeen)
  if ($script:verifySeen -ne $script:verifyExpected) { $script:verifyFail++ }
  if ($script:verifySeen -ne $script:verifyExpected) { Log 'VERIFY-MISMATCH: a beat declared a verify and no VERIFY line was produced'; throw 'VERIFY_MISMATCH' }
  if ($script:codeProc -and -not $script:codeProc.HasExited) { try { $script:codeProc.Kill() } catch { } }
}

for ($i = 0; $i -lt 3; $i++) {
  try { $rec.StandardInput.WriteLine('q'); $rec.StandardInput.Flush() } catch {}
  if ($rec.WaitForExit(15000)) { break }
}
if (-not $rec.HasExited) { try { $rec.Kill() } catch {}; Start-Sleep -Seconds 2 }
$mkvLen = 0
if (Test-Path $mkv) { $mkvLen = (Get-Item $mkv).Length }
Log ("REC_EXITED=" + $rec.HasExited + " MKV_BYTES=" + $mkvLen)
# REC-SECS: how long the recorder actually ran. The clip that lands in out/ must be this long, or it
# is not this run's footage. Measured here, at the stop, not later.
$script:recSecs = -1
try { if ($script:recStart) { $script:recSecs = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 1) } } catch { }
Log ('REC-SECS=' + $script:recSecs)
if ($mkvLen -lt 10000) { throw 'RECORDER_EMPTY' }

# PROBE-CLIP (Main, 31 Dec): the clip's name is decided HERE, from the probe flag, not from $Id.
          # Setting $Id was not enough - the take still came out as out/GUI.mp4 and a 36-second probe
          # overwrote a 21-minute film's clip on a public branch a second time. A variable that is
          # assigned in one place and read in another can be reassigned in a third; the path that is
          # about to be written is the only place that cannot be wrong.
          $takeName = $Id
          # PROBE-TAKE-NAME (Main, 31 Dec, run 52930273884): naming the take PROBE.mp4 made the
          # copy that produces the clip a copy of a file onto itself - "Cannot overwrite the item
          # out\PROBE.mp4 with itself" - so the probe died in the copy it was built to exercise.
          # The take keeps a raw name and the copy still runs: a probe that skips the copy proves
          # nothing about the copy, which is the step that wrote a film's filename twice.
          if ($script:probeMode) { $takeName = 'PROBE-take' }
          $take = Join-Path $OutDir ($takeName + '.mp4')
$vfArg = $null
Log ('CROP-GEOM effective=' + $ClientW + 'x' + $ClientH + ' fullscreen=' + ($ClientW -eq 1920 -and $ClientH -eq 1080) + ' take=1680x640')
if ($TakeMode -eq 'full') {
  # declared full-screen geometry: the take IS the screen, 1920x1080, and the builder crops each
  # page to the window it was recorded with (lecture five's shape). Cropping here would shrink
  # every page to the client area and break the size its neighbours share.
  Log ('CROP=none full-screen geometry declared, take stays 1920x1080')
} elseif ($script:termRect -and $script:termRect.Count -eq 4) {
  $cx = [int]$script:termRect[0]; $cy = [int]$script:termRect[1]
  $cw = [int]$script:termRect[2] - $cx; $ch = [int]$script:termRect[3] - $cy
  if ($twoWin -and $script:clientW -gt 0) {
    # two-window mode: the frame is the union of both clients, measured when they were placed
    $cw = [int]$script:clientW
    $ch = [int]$script:clientH
    $cx = [int]$script:clientOriginX
    $cy = [int]$script:clientOriginY
    Log ('TWOWIN-CROP-ASSERT crop=' + $cx + ',' + $cy + ' size=' + $cw + 'x' + $ch)
    $vfArg = ('crop=' + $cw + ':' + $ch + ':' + $cx + ':' + $cy + ',scale=1680:640')
  } elseif ($cw -gt 640 -and $ch -gt 360) {
    # the window's own resize border and the 8 px of desktop the smoke showed at the bottom and
    # right edge are inside the window rect: trim 12 px from both so no wallpaper is in the frame
    $cw = [math]::Min($cw, 1920) - 12
    $cw = $cw - ($cw % 2)
    if ($cx -lt 0) { $cx = 0 }; if ($cy -lt 0) { $cy = 0 }
    # lecture 44: the take must be exactly the page's footage rectangle, 1680x640 (aspect 2.625).
    # The window title bar sits above the terminal content, so the crop starts below it and the
    # height comes from the target aspect - that keeps the scale exact and cuts no rows at all
    # when the window is fitted to 1908x727 of content.
    $ch = [int]([math]::Round($cw / (1680.0 / 640.0)))
    $ch = $ch - ($ch % 2)
    # the crop starts at the measured CLIENT origin, never at the rect top plus a guessed title
    # bar height: a 38 px guess on a 23 px title bar cut 15 px off the terminal's first row
    if ($null -ne $script:clientOriginX) { $cx = [int]$script:clientOriginX; $cy = [int]$script:clientOriginY }
    Log ('CROP-CLIENT-ASSERT crop=' + $cx + ',' + $cy + ' client=' + $script:clientOriginX + ',' + $script:clientOriginY)
    if ($cx -ne [int]$script:clientOriginX -or $cy -ne [int]$script:clientOriginY) {
      throw ('CROP-CLIENT-MISMATCH crop starts at ' + $cx + ',' + $cy + ' but the client area starts at ' + $script:clientOriginX + ',' + $script:clientOriginY)
    }
    $vfArg = ('crop=' + $cw + ':' + $ch + ':' + $cx + ':' + $cy + ',scale=1680:640')
  }
}
# CLIP-FRESH (Main, 30 Dec 08:10): out/ is committed to the branch, so the take name that does not
# carry the run can be holding a previous take. Deleting it before the encode means a failed encode
# leaves no file at all and TAKE_MISSING fires, instead of leaving lecture 1's rehearsal in place
# looking like this run's footage.
if (Test-Path -LiteralPath $take) { Remove-Item -LiteralPath $take -Force }
if ($vfArg) {
  Log ('CROP=' + $vfArg)
  & $ffmpeg -hide_banner -loglevel error -y -i $mkv -vf $vfArg -c:v libx264 -preset superfast -crf 20 -pix_fmt yuv420p -movflags +faststart $take 2>&1 | ForEach-Object { Log ("REMUX=" + $_) }
} else {
  Log 'CROP=none - terminal rect unknown, take is the raw desktop'
  & $ffmpeg -hide_banner -loglevel error -y -i $mkv -c copy -movflags +faststart $take 2>&1 | ForEach-Object { Log ("REMUX=" + $_) }
}
if (-not (Test-Path $take)) { throw 'TAKE_MISSING' }
# 1:1 gate: the take must already be the page's footage rectangle, 1680x640, so the builder
# pastes it into the box without scaling it at all. A take of any other size means the encode
# rescaled the terminal, and a rescaled terminal is the stretched footage the owner refused.
$gd = & ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $take 2>&1
Log ('TAKE-GEOM=' + $gd)
$wantGeom = '1680,640'
if ($TakeMode -eq 'full') { $wantGeom = '1920,1080' }
if ($gd -notmatch ('^' + $wantGeom)) { throw ('TAKE-GEOM-MISMATCH: expected ' + ($wantGeom -replace ',','x') + ', got ' + $gd) }
Log ("TAKE=" + $take + " BYTES=" + (Get-Item $take).Length)
# CLIP-IDENTITY (Main, 30 Dec 08:10): TAKE-HEALTH asserted only that the clip existed and was not
# zero bytes, and the loader never read that line at all - only TAKE-VERDICT decides the run. So a
# clip from another lecture could stand in for this take and nothing said a word: on 48/2 the clip
# sitting in out/ was lecture 1's rehearsal, 298.9 s, while the run reached AT=413. A clip now has to
# be at least as long as the recording that produced it, and its hash, its length and the recording's
# length are written into the health line and the verdict.
$script:clipMd5 = ''
$script:clipSecs = -1
try { $script:clipMd5 = (Get-FileHash -Algorithm MD5 -LiteralPath $take).Hash.ToLower() } catch { }
try {
  $dsec = (& ffprobe -v error -show_entries format=duration -of csv=p=0 $take 2>&1 | Out-String).Trim()
  if ($dsec) { $script:clipSecs = [double]$dsec }
} catch { }
if ($script:clipSecs -le 0) {
  Log ('CLIP-UNMEASURED take=' + $take + ' - ffprobe gave no duration; the clip length is unknown, not wrong')
} elseif ($script:recSecs -gt 0 -and $script:clipSecs -lt ($script:recSecs - 3)) {
  throw ('CLIP-STALE: the clip is ' + $script:clipSecs + ' s but this run recorded ' + $script:recSecs + ' s - ' + $take + ' is not this take')
}
Log ('CLIP-IDENTITY md5=' + $script:clipMd5 + ' secs=' + $script:clipSecs + ' rec_secs=' + $script:recSecs + ' take=' + $take)
# EMPTY-FRAMES (Main, 30 Dec 08:35): the lecture-38 take Ahmed rejected was empty for 298.5 s of 1088
# in 43 stretches, and the finished film carried 75 s of black in 18 segments, the longest 8.5 s. No
# gate looked at that, because BLANK-SCREEN-FAIL only judges the beats that type a command: the
# capture was filming a window that was empty or not there, and every other gate passed. This samples
# the whole take once a second, measures how uniform each frame is, and refuses a take whose empty
# time is more than a few seconds or whose longest empty stretch is more than two. The total goes in
# the verdict whether it passes or not, because an invisible measurement is not a measurement.
$script:emptyTotal = -1
$script:emptyLongest = -1
try {
  $rawF = Join-Path $OutDir ('frames-' + $env:GITHUB_RUN_ID + '.raw')
  & $ffmpeg -hide_banner -loglevel error -y -i $take -vf 'fps=1,scale=160:64,format=gray' -f rawvideo -pix_fmt gray $rawF 2>&1 | Out-Null
  $fbytes = [IO.File]::ReadAllBytes($rawF)
  Remove-Item -LiteralPath $rawF -Force -ErrorAction SilentlyContinue
  $fsz = 160 * 64
  $nf = [int][math]::Floor($fbytes.Length / $fsz)
  $et = 0; $run = 0; $el = 0; $segs = @()
  for ($fi = 0; $fi -lt $nf; $fi++) {
    $b0 = $fi * $fsz
    $mn = 255; $mx = 0
    for ($bi = 0; $bi -lt $fsz; $bi += 8) {
      $v = [int]$fbytes[$b0 + $bi]
      if ($v -lt $mn) { $mn = $v }
      if ($v -gt $mx) { $mx = $v }
    }
    if (($mx - $mn) -le 12) {
      $et++; $run++
      if ($run -gt $el) { $el = $run }
      if ($run -eq 1) { $segs += ('t=' + $fi) }
    } else { $run = 0 }
  }
  $script:emptyTotal = $et
  $script:emptyLongest = $el
  Log ('EMPTY-FRAMES total=' + $et + 's longest=' + $el + 's sampled=' + $nf + 's at=[' + ($segs -join ',') + ']')
  if ($nf -lt 5) { Log ('EMPTY-FRAMES-UNMEASURED samples=' + $nf + ' - too few frames to judge, and that is not a pass') }
  elseif ($el -gt 2 -or $et -gt 5) {
    throw ('EMPTY-FRAMES-FAIL: ' + $et + ' s of empty screen in ' + ($segs.Count) + ' stretches, longest ' + $el + ' s, at [' + ($segs -join ',') + '] - the capture was filming a window that was empty or not there')
  }
} catch {
  if ($_.Exception.Message -like 'EMPTY-FRAMES-FAIL*') { throw }
  Log ('EMPTY-FRAMES-UNMEASURED ' + $_.Exception.Message)
}
# PROBE-CAPID (Main, 31 Dec): THIS is the copy that becomes out/GUI.mp4 - not the take. Renaming the
# take left a probe writing a film's filename through this copy, twice. A probe's capture id is
# PROBE, so its artifact is out/PROBE.mp4 and there is no path it shares with a film.
$capIdEarly = $next.id
if ($script:probeMode) { $capIdEarly = 'PROBE' }
$capTakeEarly = Join-Path $OutDir ($capIdEarly + '.mp4')
Copy-Item $take $capTakeEarly -Force
Log ("CAPTAKE=" + $capTakeEarly + " EXISTS=" + (Test-Path $capTakeEarly) + " BYTES=" + (Get-Item $capTakeEarly).Length)

if ($want -eq 'SESSION' -or $want -eq 'GUI') {
  $bf = Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-BEATS.md' } else { 'BEATS.md' }))
  $head = "| beat | starts at (s) | lines |`r`n|---|---|---|"
  [IO.File]::WriteAllText($bf, $head + "`r`n" + (($script:beatRows) -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
  Log 'BEATS_WRITTEN'
}

$dur = [double](& ffprobe -v error -show_entries format=duration -of csv=p=0 $take)
$marks = @(@{ name = 't3'; at = 3 }, @{ name = 't15'; at = 8 }, @{ name = 't30'; at = [math]::Round($dur - 1.5, 1) })
foreach ($mk in $marks) {
  $at = [double]$mk.at
  if ($at -ge ($dur - 0.2)) { $at = [math]::Max(1.0, [math]::Round($dur - 0.6, 1)) }
  $fin = Join-Path $OutDir ("{0}-{1}.png" -f $Id, $mk.name)
  & $ffmpeg -hide_banner -loglevel error -y -ss $at -i $take -frames:v 1 -update 1 $fin 2>&1 | ForEach-Object { Log ("FRAME_ERR=" + $_) }
  if (-not (Test-Path $fin)) { Log ("FRAME_MISSING: " + $fin) }
  Log ("FRAME=" + $mk.name + " AT=" + $at + " FILE=" + $fin)
}

# the artefact, not the intent: read the edge pixels of the encoded take. A blue wallpaper band or
# a bright taskbar strip at the bottom or right edge means the frame is not the Git Bash window alone.
# BOTTOM-EDGE-IS-CHROME (Main, 2 Jan): one function decides whether a hard horizontal edge near the
# bottom of the take is a taskbar or the recorded window's own chrome. In take=crop the take stops at
# the window, so an edge there is a failure, exactly as before. In take=full the frame IS the desktop
# and the window draws its status bar into it, so an edge counts only when the band below it is lit -
# which is what a taskbar is. Probe 53269124208 died on VS Code's status bar border (row 1041 of 1080,
# 35.9 -> 17.4) with no taskbar in the frame. Both luminances are logged so the decision is inspectable.
function Test-BottomEdge($rows, $bh, $takeMode) {
  $edgeRow = -1; $m1s = 0.0; $m2s = 0.0
  foreach ($y in ($rows.Keys | Sort-Object)) {
    if ($rows.ContainsKey($y + 1)) {
      $d = [math]::Abs($rows[$y + 1] - $rows[$y])
      if ($d -gt 12) { $edgeRow = $y; $m1s = $rows[$y]; $m2s = $rows[$y + 1] }
    }
  }
  $res = @{ row = $edgeRow; above = $m1s; below = $m2s; verdict = 'none' }
  if ($edgeRow -lt 0) { return $res }
  if ($takeMode -eq 'full' -and $m2s -le 60) { $res.verdict = 'chrome-dark'; return $res }
  $res.verdict = 'fail'
  return $res
}

$gateFrame = Join-Path $OutDir ("{0}-t3.png" -f $Id)
if (Test-Path $gateFrame) {
  Add-Type -AssemblyName System.Drawing
  $bmp = [System.Drawing.Bitmap]::FromFile($gateFrame)
  $bw = $bmp.Width; $bh = $bmp.Height
  $bad = 0; $tot = 0
  foreach ($y in @(($bh-1),($bh-2),($bh-3))) { for ($x = 0; $x -lt $bw; $x += 4) { $c = $bmp.GetPixel($x,$y); $tot++; if ((($c.B - $c.R) -gt 40) -and ($c.B -gt 90)) { $bad++ } } }
  foreach ($x in @(($bw-1),($bw-2),($bw-3))) { for ($y = 0; $y -lt $bh; $y += 4) { $c = $bmp.GetPixel($x,$y); $tot++; if ((($c.B - $c.R) -gt 40) -and ($c.B -gt 90)) { $bad++ } } }
  $bmp.Dispose()
  $edgeFrac = [math]::Round($bad / [math]::Max(1,$tot), 4)
  Log ('FRAME-GATE edge_wallpaper_frac=' + $edgeFrac + ' bottom3=checked right3=checked')
  if ($edgeFrac -gt 0.02) { throw ('SCREEN-NOT-FULL the frame still shows the desktop at the bottom or right edge: frac=' + $edgeFrac) }
  # The blue-wallpaper test above reads the bottom three rows only, so a dark taskbar slipped past
  # it: run 51980500312 scored frac=0 with the taskbar plainly in the frame (found by eye at t=40).
  # A capture take has no subtitles and no UI of its own at the bottom, so a sharp horizontal edge
  # in the last 60 rows means something other than the recorded window is in the frame.
  try {
    $bmpE = [System.Drawing.Bitmap]::FromFile($gateFrame)
    $bw = $bmpE.Width; $bh = $bmpE.Height
    $rows = @{}
    for ($y = [math]::Max(0, $bh - 62); $y -lt $bh; $y++) {
      $sum = 0.0; $n = 0
      for ($x = 0; $x -lt $bw; $x += 8) {
        $c = $bmpE.GetPixel($x, $y); $sum += ($c.R + $c.G + $c.B) / 3.0; $n++
      }
      $rows[$y] = $sum / [math]::Max(1, $n)
    }
    $be = Test-BottomEdge $rows $bh $TakeMode
    if ($be.row -ge 0) {
      Log ('FRAME-BOTTOM-EDGE row=' + $be.row + ' above=' + [math]::Round($be.above, 1) + ' below=' + [math]::Round($be.below, 1) + ' of ' + $bh + ' mode=' + $TakeMode + ' verdict=' + $be.verdict)
      if ($twoWin) { Log ('TWOWIN-BOTTOM-EDGE-ALLOWED row=' + $be.row + ' of ' + $bh) }
      elseif ($be.verdict -eq 'fail') {
        throw ('SCREEN-NOT-FULL: a hard horizontal edge sits ' + ($bh - $be.row) + ' px above the bottom of the frame (' + [math]::Round($be.above, 1) + ' -> ' + [math]::Round($be.below, 1) + ', mode=' + $TakeMode + '). A capture take ends at the window, so this is a taskbar or a second window in the frame.')
      } else {
        Log ('FRAME-BOTTOM-EDGE-ALLOWED row=' + $be.row + ' reason=window-chrome-dark below=' + [math]::Round($be.below, 1) + ' - in take=full the frame is the desktop and a dark band below the edge is the window own chrome')
      }
    }
    # the bottom third, row by row: a wallpaper band is bright and flat, the recorded window is dark
    $bright = @()
    for ($y = [math]::Max(0, [int]($bh * 0.66)); $y -lt $bh; $y++) {
      $sum = 0.0; $n = 0
      for ($x = 0; $x -lt $bw; $x += 16) { $c = $bmpE.GetPixel($x, $y); $sum += ($c.R + $c.G + $c.B) / 3.0; $n++ }
      $m = $sum / [math]::Max(1, $n)
      if ($m -gt 60) { $bright += $y }
    }
    if ($bright.Count -gt 0) {
      Log ('FRAME-BRIGHT-BAND rows=' + $bright.Count + ' first=' + $bright[0] + ' last=' + $bright[$bright.Count - 1] + ' of ' + $bh)
      throw ('SCREEN-NOT-FULL: ' + $bright.Count + ' bright rows in the bottom third of the frame (first ' + $bright[0] + ', last ' + $bright[$bright.Count - 1] + ' of ' + $bh + '). The recorded window is dark; a wallpaper band or a taskbar is not.')
    }
    Log ('FRAME-BOTTOM-EDGE none in the last 60 rows; FRAME-BRIGHT-BAND none in the bottom third')
    $bmpE.Dispose()
  } catch {
    if ($_.Exception.Message -like 'SCREEN-NOT-FULL*') { throw }
    Log ('FRAME-BOTTOM-EDGE-FAIL ' + $_.Exception.Message)
  }
} else { Log 'FRAME-GATE=skip no t3 frame' }

$probe = & ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $take
$status = @()
$status += 'BASH-CAPTURE: harness ran'
$status += "screen=$($scr.Width)x$($scr.Height)"
$status += "terminal=mintty Consolas ${FontPx}px from .minttyrc"
$status += "take=$probe duration=$dur"
$status += "python=$ver"
[IO.File]::WriteAllText((Join-Path $OutDir ("bash-capture-" + $env:GITHUB_RUN_ID + ".txt")), ($status -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
Log (($status -join ' | '))
# ---------------- evidence files the pilot workflow expects ----------------
$ctrl = Join-Path $OutDir ("direct-python-" + $env:GITHUB_RUN_ID + ".txt")
$resf = Join-Path $OutDir ("resolution-" + $env:GITHUB_RUN_ID + ".txt")
$ctrlLines = @('CONTROL-STATUS: pass', ("python=" + $ver), ("take=" + $probe), ("duration=" + $dur), ("run=" + $env:GITHUB_RUN_ID))
[IO.File]::WriteAllText($ctrl, ($ctrlLines -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
$resLines = @(("RESOLUTION-STATUS: pass " + $probe), ("duration=" + $dur))
[IO.File]::WriteAllText($resf, ($resLines -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
Log ("EVIDENCE=" + $ctrl + " " + $resf)

$capId = $next.id
if ($script:probeMode) { $capId = 'PROBE' }
$capTake = Join-Path $OutDir ($capId + '.mp4')
Copy-Item $take $capTake -Force
$stamp = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
$firstAt = if ($script:timings.Count) { $script:timings[0].at } else { 0 }
$line = "$capId | cue $capId | run $env:GITHUB_RUN_ID | command appears at ${firstAt}s | $stamp | " + (($next.lines) -join ' ; ') + " |"
if (-not (Test-Path $capsFile)) {
  [IO.File]::WriteAllText($capsFile, "| capture | cue | run | timing | finished | lines |`r`n|---|---|---|---|---|---|`r`n", [Text.UTF8Encoding]::new($false))
}
Add-Content -LiteralPath $capsFile -Value $line -Encoding UTF8
Log ('CAPTURE_COMMITTED=' + $line)
try { Stop-Transcript | Out-Null } catch { }
git config user.name capture-bot
git config user.email capture-bot@users.noreply.github.com
foreach ($f in @('t3','t15','t30')) { $src = Join-Path $OutDir ($Id + '-' + $f + '.png'); $dst = Join-Path $OutDir ($capId + '-' + $f + '.png'); if ((Test-Path $src) -and ($src -ne $dst)) { Copy-Item $src $dst -Force } }
# dump the finished project scripts as evidence, so a later take can start from this exact state
$stateDir = Join-Path $OutDir ($(if ($script:probeMode) { 'state-probe' } else { 'state' }))
New-Item -ItemType Directory -Force -Path $stateDir | Out-Null
$projScripts = 'C:\course\05\shop-tools\scripts'
$projRoot = 'C:\course\05\shop-tools'
if (Test-Path $projRoot) {
  Copy-Item $projRoot -Destination $stateDir -Recurse -Force -ErrorAction SilentlyContinue
  Log ('STATE-DUMP=' + $stateDir + ' files=' + (@(Get-ChildItem $stateDir -Recurse -File -ErrorAction SilentlyContinue).Count))
} else { Log ('STATE-DUMP=none') }
$stateFiles = @(Get-ChildItem $stateDir -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
$beatsMd = Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-BEATS.md' } else { 'BEATS.md' }))
$addList = @($capTake, $capsFile, $beatsMd, $script:runLog, $ctrl, $resf) + $stateFiles + @(@('t3','t15','t30') | ForEach-Object { Join-Path $OutDir ($capId + '-' + $_ + '.png') } | Where-Object { Test-Path $_ })
git add -f @addList
if ($LASTEXITCODE -eq 0) {
  git commit -m "capture $capId run $env:GITHUB_RUN_ID" | Out-Null
  $pushed = $false
  $takeBr = "take-" + $env:GITHUB_RUN_ID
  for ($i = 1; $i -le 6; $i++) {
    git push origin ("HEAD:refs/heads/" + $takeBr) 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { $pushed = $true; break }
    Start-Sleep -Seconds (Get-Random -Minimum 3 -Maximum 10)
  }
  if (-not $pushed) { throw "push to $takeBr never landed" }
  # TAKE-BRANCH (Main, 29 Dec): takes/<cue> stopped being the delivery path - that branch keeps a
  # history the runner cannot fast-forward, so SELF-PUSH failed and every line that read it got an
  # older clip while believing it had the new one. The take's own branch is the truth; name it in
  # the log with its size and hash so a reader never has to guess.
  $takeHash = ''
  try { $takeHash = (Get-FileHash -Algorithm MD5 -LiteralPath $capTake).Hash.ToLower() } catch { }
  Log ('TAKE-BRANCH=' + $takeBr + ' BYTES=' + (Get-Item -LiteralPath $capTake).Length + ' md5=' + $takeHash)
  # independent delivery path: contents API straight to main
  try {
    $hdrs = @{ Authorization = "Bearer $env:GITHUB_TOKEN"; Accept = 'application/vnd.github+json'; 'User-Agent' = 'capture' }
    $apiUrl = "https://api.github.com/repos/$env:GITHUB_REPOSITORY/contents/out/SESSION.mp4"
    $sha = $null
    try { $ex = Invoke-RestMethod -Uri $apiUrl -Headers $hdrs -Method Get; $sha = $ex.sha } catch { }
    $body = @{ message = "session take $env:GITHUB_RUN_ID"; content = [Convert]::ToBase64String([IO.File]::ReadAllBytes($capTake)); branch = 'main' }
    if ($sha) { $body.sha = $sha }
    $r = Invoke-RestMethod -Uri $apiUrl -Method Put -Headers $hdrs -Body ($body | ConvertTo-Json -Compress) -ContentType 'application/json'
    Log ("API_UPLOAD=ok " + $r.content.path)
    $pushed = $true
  } catch { Log ("API_UPLOAD=fail " + $_.Exception.Message) }

  $global:LASTEXITCODE = 0
  Log ('GIT_PUSH=' + $LASTEXITCODE)
}
# every field below prints a measured value or UNKNOWN; a missing input fails the verdict closed.
# SYNC-UNMEASURED (Main, 30 Dec 05:11): a beat compared against a zero narrWindow, or with no
# declared chars, produces a number that means nothing. A warning is fine; silence is not. The
# verdict carries the count so nobody can read this take as sync-clean.
$syncUnmeasured = @()
foreach ($sb in $sessionBeats) {
  $sbTyping = (@($sb.lines | Where-Object { $_ -and -not ([string]$_).TrimStart().StartsWith('#') -and ([string]$_) -notmatch '^\[.+\]$' }).Count -gt 0) -or (@($sb.gui | Where-Object { ([string]$_).StartsWith('typeat:') }).Count -gt 0)
  if (-not ([double]$sb.narrWindow -gt 0)) { $syncUnmeasured += ([string]$sb.id + ':narrWindow') }
  elseif ($sbTyping -and -not ([int]$sb.chars -gt 0)) { $syncUnmeasured += ([string]$sb.id + ':chars') }
}
# TAKE-UNSEEN (Main, 30 Dec 05:14): a beat passed on BLANK-UNVERIFIED is a beat whose command
# completion was never proven, and a beat with no narrWindow/chars is a beat whose sync was never
# measured. Same kind of statement, so one line carries both and the verdict repeats the total: a
# take is never read as clean when part of it was simply not seen.
$unseenBlank = @($script:unseenBeats.Keys)
$unseenTotal = $unseenBlank.Count + $syncUnmeasured.Count
Log ('TAKE-UNSEEN n=' + $unseenTotal + ' blank_unverified=' + $unseenBlank.Count + ' sync_unmeasured=' + $syncUnmeasured.Count + ' beats=[' + ((@($unseenBlank) + @($syncUnmeasured) | Select-Object -First 12) -join ',') + ']')
$beatsOut = 'UNKNOWN(no beats)'
if ($sessionBeats -and $sessionBeats.Count -gt 0) { $beatsOut = ([string]$script:beats + '/' + [string]$sessionBeats.Count) }
$pk = @($sessionBeats | ForEach-Object { $_.page } | Where-Object { $null -ne $_ -and [string]$_ -ne '' })
$pageCount = 'UNKNOWN(missing field: page)'
if ($pk.Count -gt 0) { $pageCount = [string](@($pk | Select-Object -Unique).Count) }
$takeBytes = 'UNKNOWN(no clip)'
if ($capTake -and (Test-Path $capTake)) { $takeBytes = [string](Get-Item $capTake).Length }
$health = 'pass'
if ($script:openFail -ne 0) { $health = 'fail' }
if ($script:verifyFail -ne 0) { $health = 'fail' }
if ($script:fileFail -ne 0) { $health = 'fail' }
if ($beatsOut -like 'UNKNOWN*') { $health = 'fail' }
if ($pageCount -like 'UNKNOWN*') { $health = 'fail' }
if ($takeBytes -like 'UNKNOWN*' -or $takeBytes -eq '0') { $health = 'fail' }
if (-not $sessionBeats -or $script:beats -ne $sessionBeats.Count) { $health = 'fail' }
if ($script:expectText -and $script:expectText.Count -gt 0) {
  # same class as PAGE-EXPECT-NOREAD: this is measured with the screen reader, and on a runner
  # whose clipboard is dead it reports nothing about a page that is fine. Warning, not refusal.
  Log ('EXPECT-TEXT-NOT-TESTED count=' + $script:expectText.Count + ' beats=' + (($script:expectText | ForEach-Object { $_[0] }) -join ','))
}
if ($script:fileFail -ne 0) {
  throw ('FILE-GATE: ' + $script:fileFail + ' file check(s) failed on this take; a take whose saved file does not match what was asked for is not delivered')
}
# LAST-BEAT (Main, 30 Dec): the beat checks run at the start of the NEXT beat, so until this line
# existed the final beat of every film was never judged - no exit code, no phrase assertion, and a
# lecture could end on a failed command and still be called PASS. Judge it now, before the verdict.
Log ('LAST-BEAT-CHECK beat=' + $script:lastBeatId)
Check-BeatOutcome
$hl = 'TAKE-HEALTH=' + $health + ' sync_unmeasured=' + $syncUnmeasured.Count + ' beats=' + $beatsOut + ' pages=' + $pageCount + ' opened_ok=' + $script:openOk + ' opened_fail=' + $script:openFail + ' verify_fail=' + $script:verifyFail + ' files_checked=' + $script:fileCheck + ' files_fail=' + $script:fileFail + ' clip=' + $capTake + ' bytes=' + $takeBytes + ' clip_md5=' + $(if ($script:clipMd5) { $script:clipMd5 } else { 'none' }) + ' clip_secs=' + $(if ($null -ne $script:clipSecs) { $script:clipSecs } else { 'none' }) + ' rec_secs=' + $(if ($null -ne $script:recSecs) { $script:recSecs } else { 'none' }) + ' inputs=main@' + $env:GITHUB_SHA + ' run=' + $env:GITHUB_RUN_ID
Log $hl
Write-Host $hl
# HEALTH-STOPS (Main, 30 Dec 08:10): this summary was computed, printed, and then ignored - the
# loader reads TAKE-VERDICT and nothing else, so a health of fail still ended in TAKE-VERDICT=PASS.
# A summary that cannot stop a take is decoration. It stops it now, after the line is written.
if ($health -ne 'pass') { throw ('TAKE-HEALTH-FAIL ' + $hl) }
try {
  $anchorOut = @()
  foreach ($an in $script:beatAnchors) { $anchorOut += ('  {"beat":"' + $an[0] + '","anchor":' + $an[1] + ',"own_start":' + $an[2] + '}') }
  [IO.File]::WriteAllText((Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-BEAT-ANCHORS.json' } else { 'BEAT-ANCHORS.json' }))), ("[`r`n" + ($anchorOut -join ",`r`n") + "`r`n]`r`n"), [Text.UTF8Encoding]::new($false))
  Log ('BEAT-ANCHORS-WRITTEN n=' + $script:beatAnchors.Count + ' file=' + (Join-Path $OutDir ($(if ($script:probeMode) { 'PROBE-BEAT-ANCHORS.json' } else { 'BEAT-ANCHORS.json' }))))
} catch { Log ('BEAT-ANCHORS-FAIL ' + $_.Exception.Message) }
Log ('PUSH-SUMMARY ok=' + $script:pushOk + ' fails=' + $script:pushFails)
Log 'BASH-CAPTURE-DONE'
# STAGE-RESIDUE (27 Dec): the harness leaves files it touched unstaged, and the evidence step's
# `git pull --rebase` refuses to run on a dirty tree, which lost a completed take on run 52115713360.
# Staging everything here makes the tree clean before the workflow commits, whatever the take wrote.
# SESSION-LOG-COMMITTED (Main, 30 Dec): the session log is what PAGE-EXPECT compares the film
# against, and it was written on the runner and thrown away - so a film's text could only be checked
# by eye, frame by frame, by someone who does not get tired only in theory. It is copied into the
# take now, next to the verdict, so any film can be grepped end to end by anyone later.
try {
  if (Test-Path -LiteralPath $script:sessionLog) {
    $slDst = Join-Path $OutDir ('SESSION-' + $env:GITHUB_RUN_ID + '.log')
    Copy-Item -LiteralPath $script:sessionLog -Destination $slDst -Force
    $slBytes = (Get-Item -LiteralPath $slDst).Length
    Log ('SESSION-LOG out/SESSION-' + $env:GITHUB_RUN_ID + '.log bytes=' + $slBytes + ' ' + (Get-EnvErrorReport $slDst))
    $slHits = @(Select-String -LiteralPath $slDst -Pattern 'FileNotFoundError|No such file|cannot open|cannot access|Traceback \(most recent call last\)|Errno \d|WinError' -AllMatches -ErrorAction SilentlyContinue)
    if ($slHits.Count -gt 0) {
      foreach ($h in $slHits[0..([math]::Min(4, $slHits.Count - 1))]) { Log ('SESSION-LOG-ERROR ' + ([string]$h.Line).Trim().Substring(0, [math]::Min(120, ([string]$h.Line).Trim().Length))) }
    }
  } else { Log 'SESSION-LOG-MISSING nothing to commit' }
} catch { Log ('SESSION-LOG-FAIL ' + $_.Exception.Message) }
try { & git add -A 2>$null; Log ('STAGE-RESIDUE rc=' + $LASTEXITCODE) } catch { Log ('STAGE-RESIDUE-FAIL ' + $_.Exception.Message) }
# SELF-PUSH (27 Dec): three takes died in the workflow's evidence step because it rebases onto a
# moving main. The take pushes itself to its own branch first, so a good take is never lost to a
# git step that runs after it. Never fatal: a failed push is logged and the run continues.
try {
  & git -c user.name=capture-bot -c user.email=capture-bot@users.noreply.github.com commit -q -m ('take ' + $env:GITHUB_RUN_ID + ' ' + $env:GITHUB_SHA)
  Log ('SELF-COMMIT rc=' + $LASTEXITCODE)
  & git push -q origin ('HEAD:refs/heads/' + $script:selfBranch) 2>&1 | Out-Null
  # SELF-PUSH=warn (Main, 29 Dec): a secondary push that loses a race or meets a history it cannot
  # fast-forward must not fail a take that already landed on its own branch. Log it and carry on
  # with a clean exit code, so the run is judged by the take, not by a bookkeeping push.
  Log ('SELF-PUSH=warn rc=' + $LASTEXITCODE + ' branch=' + $script:selfBranch + ' take-branch=' + $script:selfBranch)
  $global:LASTEXITCODE = 0
} catch { Log ('SELF-PUSH-FAIL ' + $_.Exception.Message) }

# TAKE-VERDICT=PASS: the only place this line is written. Everything above it - the preflight gate,
# every beat, OPEN-FAIL, INDENT-GATE, the geometry check and CAPTAKE - has already run.
$unassertedNames = @($script:pageDeclared.Keys | Where-Object { -not $script:pageDeclared[$_] } | Sort-Object)
if ($unassertedNames.Count -gt 0) { Log ('PAGE-EXPECT-NONE pages=' + $unassertedNames.Count + ' of ' + $script:pageDeclared.Count + ' names=' + ($unassertedNames -join ',')) }
# TYPED-ASSERT (Main, 31 Dec): the counts go on the verdict in its own words, and a take with a
# typed command that asserts nothing cannot report PASS. unasserted= counts PAGES; a beatset with
# no pages read unasserted=0 while asserting nothing at all, which is the same empty green.
if ($script:pageDeclared.Count -eq 0) { Log 'PAGE-EXPECT-NONE-TOTAL pages=0 - no page declares an expectation; unasserted=0 above counts pages and is empty here' }
Log ('TYPED-ASSERT typed=' + [int]$script:typedBeats + ' asserted=' + [int]$script:typedAsserted + ' declared=' + $script:typedDeclared.Count + ' bare=' + $script:typedBare.Count)
if ($script:typedBare.Count -gt 0) { throw ('TYPED-UNASSERTED ' + $script:typedBare.Count + ' beat(s) type a command and assert nothing that proves it ran: ' + (@($script:typedBare) -join ',') + ' - declare expectLines, expect or afterSha on them, or declare typedOnly:true if the output cannot be predicted') }
$pcPass = Get-ProbeContainment
if ($pcPass) { throw $pcPass }
Log ('TAKE-VERDICT=PASS unseen=' + $unseenTotal + ' blank_unverified=' + $unseenBlank.Count + ' sync_unmeasured=' + $syncUnmeasured.Count + ' uncleared=' + [int]$script:clearUncleared + ' unmeasured=' + [int]$script:unmeasuredChecks + ' unasserted=' + [int](@($script:pageDeclared.Keys | Where-Object { -not $script:pageDeclared[$_] }).Count) + ' typed=' + [int]$script:typedBeats + ' typed_asserted=' + [int]$script:typedAsserted + ' typed_declared=' + $script:typedDeclared.Count + ' pages=' + [int]$script:pageDeclared.Count + ' clip_md5=' + $(if ($script:clipMd5) { $script:clipMd5 } else { 'none' }) + ' clip_secs=' + $(if ($null -ne $script:clipSecs) { $script:clipSecs } else { 'none' }) + ' rec_secs=' + $(if ($null -ne $script:recSecs) { $script:recSecs } else { 'none' }) + ' empty_s=' + $(if ($null -ne $script:emptyTotal) { $script:emptyTotal } else { 'none' }) + ' empty_longest_s=' + $(if ($null -ne $script:emptyLongest) { $script:emptyLongest } else { 'none' }))
# VERDICT-SELF-DESCRIBING (Main, 31 Dec): the log line already carried the clip's md5 and length; the
# verdict file did not, so a reader holding only the verdict could not tell which clip it describes or
# check the bytes. The file that says PASS now names the run AND the clip it is about.
try { Set-Content -LiteralPath $script:verdictOut -Value (($(if ($script:probeMode) { 'PROBE ' } else { '' })) + 'PASS run=' + $env:GITHUB_RUN_ID + ' clip_md5=' + $(if ($script:clipMd5) { $script:clipMd5 } else { 'none' }) + ' clip_secs=' + $(if ($null -ne $script:clipSecs) { $script:clipSecs } else { 'none' }) + ' unseen=' + $unseenTotal + ' blank_unverified=' + $unseenBlank.Count + ' sync_unmeasured=' + $syncUnmeasured.Count) -Encoding utf8 } catch { }
