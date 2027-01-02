# Capture harness gates (added 2026-12-25)

The live harness is `scripts/capture-l1.ps1`. `scripts/capture-l1-l5.ps1` carries the same bytes
for anyone who looks for it under that name; dispatch uploads the `capture-l1-l5.ps1` working copy
to `scripts/capture-l1.ps1` on main.

Five gates and one speed change were added on 2026-12-25 while shooting lecture 5 part two. Each one
exists because a specific take shipped or nearly shipped something wrong. They are enforcement, not
warnings: a violated gate throws and the run fails.

## 1. PRESTAGE (setup runs off camera)
`prestage` lines run before the shell and the editor are opened. A page that needs a file, a settings
file or a directory has it there when the camera starts. Rule from the user: no setup command may run
while the camera rolls. A page that needs a mid-page change is split into two pages, never hidden with
`clear`. Logs `PRESTAGE-OK`.

## 2. FIXTURE-STALE (every page declares its inputs)
A beat declares `fixtures` (path -> sha256) and `fixturesAbsent`. The harness verifies them before the
beat runs, with line endings normalised so a CRLF checkout and an LF asset compare equal. If a file is
not what the page expects, the run fails with `FIXTURE-STALE` instead of filming the wrong starting
state.

## 3. EDIT-MISMATCH (the page declares the file it leaves behind)
A beat that edits a file declares `afterSha` for it. After the save the harness reads the file, hashes
it with line endings normalised, compares, and fails with `EDIT-MISMATCH` when it differs. It also logs
`GUI=file-after` (size and raw hash), `GUI=file-text` (the whole text, so the reviewer reads the file
and not only its hash) and `GUI=file-hex` on a mismatch.

This gate caught two real defects on 2026-12-25: a page that typed its two new lines after the line
they had to precede, and a page where a typed line merged into the following line because the cursor
sat before existing text.

## 4. PAGE-CLOSED (a beat that opens a program closes it)
A page that starts a program must end with it closed. The next page never inherits a running program,
and a command typed into a live program is a failed take, not a style issue. Logs `PAGE-CLOSED`.

## 5. SAVE-FAILED (a save that did not happen is a failure)
After `^s` the harness checks the file on disk actually changed. A save that silently did nothing fails
the run with `SAVE-FAILED` instead of filming a page whose edit never landed.

## Typing speed
`$script:TypeCharMs` is 110 ms per character (about 8 characters a second), which is the rate the band
counts its typing beats at. It was 190 ms, about 2.9 characters a second, which made every typing page
two to four times longer than its narration and left the learner watching a slow cursor. Lecture 5 part
two was shot at the old rate; lecture 6 onward uses 110.

## Reading a failed run
The job log carries, per beat: `BEAT_START`, `PRESTAGE-OK`, `FIXTURE-OK`/`FIXTURE-STALE`,
`GUI=typeat`, `GUI=savecheck`, `GUI=file-after`, `GUI=file-text`, `EDIT-OK`/`EDIT-MISMATCH`,
`PAGE-CLOSED`. Start from the last `##[error]` and read upward.

## 6. DUCKDB-OK / DUCKDB-MISMATCH (the analysis library the content is built on)
Lecture 44 prints the duckdb version and runs duckdb queries on six pages. On 2026-12-25 the
capture runner had no duckdb at all: `import duckdb` raised ModuleNotFoundError on the pinned
Python 3.14.11 and on the hosted 3.12.10. A take would have filmed an import error where the
numbers belong.

The harness now pins `duckdb==2.0.1`, installs it before the camera opens when it is missing,
and reads the version back through the interpreter. A different version throws
`DUCKDB-MISMATCH` and the run fails; a good one logs `DUCKDB-OK 2.0.1`. `CAPTURE_DUCKDB_VERSION`
overrides the pin for a single run, which is how the gate itself is tested.

## 7. DISPLAY (the take is 1920x1080, set by the harness itself)
The runner boots at 1024x768. Until 2026-12-27 the harness read the screen and threw
`SCREEN_NOT_1080P` if it was not 1080p, and the only workflow that fixed the mode first was
`l1-rehearsal.yml`. A dispatch through `l1-timed.yml` therefore died 40 s in, before any page:
run 52086680059, `SCREEN=1024x768`.

The harness now sets the mode itself, before its own check, and logs `DISPLAY_SET rc=<code>`
followed by `SCREEN=<w>x<h>`. Any workflow that runs it gets a 1080p screen, and the old check
stays as the proof: if the mode did not take, the run still fails with `SCREEN_NOT_1080P`, now
carrying the `DISPLAY_SET` value in the message. Verified on run 52087011705: `DISPLAY_SET rc=0`,
`SCREEN=1920x1080`.

## 8. WARM (the editor the take opens on is not empty)
The preflight gate refuses to record a screen whose editor shows almost no text rows. The warm
step opens VS Code on a path before the clock starts, but it read that path only from
`out/BEATSET-L5.json`, `out/BEATSET-L1.json` or `out/BEATSET.json`. Any other lecture opened an
empty editor and died at the gate: run 52087011705 for lecture 6,
`PREFLIGHT-GATE-FAIL EMPTY editor shows almost no text rows (5.6% of rows inked)`.

The warm list now starts with the lecture's own bitsets (`out/BEATSET-L6P2.json`,
`out/BEATSET-L6.json`) before the older names, and a bitset declares its warm path in a `warm`
field, for example `"warm": "C:/course/06/shop-orders/scripts/day_list.py"`. Point it at a file
with content, not at an empty folder: the gate measures inked rows. The chosen path is logged as
`WARM-FROM-BEATSET=<path>`.

## 9. TYPE-MS (a page may set its own typing rate)
`$script:TypeCharMs` is the global 110 ms per character. A beat may now carry `typeMs` to set the
rate for that page only; absent or 0 keeps 110, so no existing bitset changes behaviour. It exists
because a page whose narration is 14 s cannot hold 8 typed lines at 110 ms: the footage would run
to twice its audio. The band a page may use is 45-120 ms per character (Main, 27 Dec 2026). The rate
is a production setting: the lines typed, their order and every step stay the kit's. Footage is
never time-compressed afterwards, no step is dropped and no line is trimmed. The chosen rate is
logged as `TYPE-MS=<ms> BEAT=<id>`.

## 10. SAVE-OPEN (a file created with `save:` becomes the page's open file)
`afterSha` and the read-back block hang off `key:^s` and only run when `$script:openPath` is set.
Only the `open:` branch set it, so every file a page created with `save:` was saved with no content
check at all: lecture 10's smoke (run 52091839994) declared `afterSha` on `scripts/first.py` and the
log carried no `EDIT-`, no `GUI=file-text`, no `files_checked`. The `save:` branch now sets
`$script:openPath = $lp` after the file exists, so the next `^s` verifies it.

## 11. FITCODE-LIFT (an editor frame starts at the tab strip, not mid-menu)
The take is cropped from the terminal's client origin. A maximised editor draws its title and menu
rows above that point, so every editor frame began with a half-cut line of menu text (lecture 10
smoke, t=130 s). `fitcode` now moves the window until the editor's client area starts exactly at the
crop origin and throws `FITCODE-LIFT-FAIL` if it does not land within 2 px. Logged as
`FITCODE-LIFT dx= dy= rect= client= crop=`.

## Changing the harness

Any change to `assets/harness/capture-l1.ps1` reaches a take only after every capture line is pinged
and its branch is re-synced, because each line runs the harness from its own branch. After a push to
main, tell every line to pull `assets/harness/capture-l1.ps1` before dispatching.

The guard is branch-local: the file that executes must be that branch's `assets/harness/capture-l1.ps1`,
and the run logs `HARNESS-PIN <hash>` for it. The guard never compares with main, so a line is never
refused just because main moved.

## 12. PREFLIGHT-CROP (the crop is measured from the frame, not assumed)
The pre-flight visual scan measured a fixed band of rows, 84..761, which is right for a 1920x1080 shot
and wrong for every other one. Probe run 53267550623 shot 1429x804 and the scan read rows that are not
in the film at all, while the desktop sat inside the crop on both sides. The crop is now derived from
the shot's own height (`top = H*84/1080`, `bot = H*761/1080`) and logged as
`PREFLIGHT-CROP frame=WxH top= bot=`. A rule fix, not a page exception: no page changed, and a
1920x1080 frame still produces the same 84..761 rows. Proof it still refuses: see 13.

## 13. PANEL-IS-A-BAND (a panel or a dialog has a minimum height)
A run of light rows counted as a "panel" at any height, so the editor's one-row separator and its
two-row status bar were flagged and the take died on them: `panel rows 426..426 inside the crop` and
`panel rows 668..669 inside the crop` (run 53267550623, on a 1429x804 frame). A panel or a dialog is
tens of rows tall. The decision is now one function, `Test-PanelRows($rowLight,$height,$top,$bot,$minRows=8)`,
so it can be tested without a screen, and it still refuses a real panel: rows 300..360 (61 rows) and
rows 100..700 (601 rows) both fail with the rows named, while the same separator under `minRows 1`
reproduces the old false positive. The light-band detector itself is unchanged; only the minimum height
is new. Rule fix, not a softening: nothing that is actually a panel passes. Run 53268247113 then logged
`PREFLIGHT-VISUAL PASS` on the same frame that killed its predecessor.

## 14. PREOPEN-BEFORE-CLOCK (a beat that reads a file opens it before its clock starts)
Probe run 53268247113 filmed 20b_01 with `BEAT_START=20b_01 AT=9.715` and `OPEN-OK file=cli.py` at
~11.2 s. The frame at t_start+0.5 s showed an empty editor with the VS Code watermark: the beat's first
second and a half described a file the screen was not showing yet. A beat whose GUI actions are one
`open:` and nothing else now runs that open BEFORE `BEAT_START`; the open lands in the previous beat's
tail, the same principle as PRE-BEAT-WAIT. The clock then starts after OPEN-OK and logs
`BEAT_START=<id> AT=<t> after=open file=<path>`. Decisions are logged, not silent: `PREOPEN-PLAN` (this
beat opens first), `PREOPEN-SKIP reason=opensFile-declared` (the beat's point IS the opening, declared
`opensFile: true`), `PREOPEN-SKIP reason=open-and-act-in-one-beat` (a beat that opens and types cannot be
split by the harness; its page needs two beats), `PREOPEN-SKIP reason=no-open-action`. The anchor is not
consumed early: a deferred beat logs `BEAT-ANCHOR-DEFERRED` and writes the anchor with the real start
once the open has landed.

Status: implemented and parse-clean (harness sha256 12bcf0660716…). The first placement of the
detection block went into the other beat loop, which does not own the GUI block, so probe 53269124208
logged no PREOPEN line and kept the old order - a fix that never ran. It is now in the loop that owns
the GUI block; a green probe is still owed before this section is called proven.

## 15. BOTTOM-EDGE-IS-CHROME (in a full take, a bottom edge counts only when the band below it is lit)
The bottom-edge test read the last 62 rows for any luminance jump over 12 and called it a taskbar. Its
premise, "a capture take ends at the window", holds in `take=crop` and not in `take=full`, where the
take IS the desktop and the recorded window draws its own chrome into the bottom rows. Probe run
53269124208 died on exactly that: `SCREEN-NOT-FULL: a hard horizontal edge sits 39 px above the bottom
of the frame (35.1 -> 17.4)`. The pixels say row 1041 of 1080 is the top border of VS Code's status bar
(`Ln 1, Col 1 · Spaces: 4 · UTF-8 · LF · Python`) and the band below it sits at luminance ~24. There
was no taskbar in the frame.

The decision is now one function, `Test-BottomEdge($rows,$bh,$takeMode)`: in `full` mode an edge is
`chrome-dark` (allowed, logged) when the band below it is at or under 60, and `fail` otherwise. In
`crop` mode nothing changed - an edge near the bottom is still a failure, because the take stops at the
window. Both luminances are logged either way: `FRAME-BOTTOM-EDGE row= above= below= mode= verdict=`,
and an allowed edge adds `FRAME-BOTTOM-EDGE-ALLOWED row= reason=window-chrome-dark below=`.

Positive proof, on the same function the harness calls (the planted frame is attached to the run report
and kept as `L16P0-planted-taskbar.png`): the real frame's status bar gives `row=1041 above=36
below=23.6 verdict=chrome-dark` in full mode and `verdict=fail` in crop; a copy of that frame with 40
lit rows (luminance 235) planted at the bottom gives `row=1039 above=18.9 below=235 verdict=fail` in
both modes. The rule does not pass a taskbar; it stops calling a dark status bar one.

## 16. PRECHECK-NAMES-THE-BEATS (a refusal has to say which beats and why)
Run 53270828294 was refused by the beatset precheck and `out/PRECHECK.txt` recorded only
`BEATSET-PRECHECK FAIL` with no beats and no reason. The checker's messages carry the cue text, which
is Arabic, and on the runner's non-UTF-8 console the print of the first failing line killed the process
before the summary: the loader's recorder then had nothing to record. A refusal nobody can act on is the
same defect as a gate that passes without measuring. `scripts/check-beatset-text.py` now reconfigures
stdout to UTF-8 (`STDOUT-UTF8`), so the four `CUE-PROMISES-NO-ASSERTION` lines reach the file.
Evidence: the same beatset through the same checker now prints
`CUE-PROMISES-NO-ASSERTION beat=16_06`, `17_06`, `20b_01`, `21_05` and `BEATSET-TEXT … cue_promises=4 failed=4`.

## 17. VERDICT-NOT-INHERITED and VERDICT-RUN-ID (a verdict belongs to the run that wrote it)
`capture/l16p1` was cut from `capture/l16` and began life carrying `out/VERDICT.txt` reading
`PASS run=53041727683 …` from 31 December. The precheck exits before the loader's freshness test, so a
refused run left that PASS on the branch, and any reader that took the file at face value would have
called the branch green. Two changes, both in `scripts/capture-l1.ps1`:
- `VERDICT-NOT-INHERITED`: both `VERDICT.txt` and `PROBE-VERDICT.txt` are removed at the top of the
  loader, before anything can fail, so a run that never writes its own verdict leaves none at all.
  Logged as `VERDICT-CLEARED <name> - inherited from an earlier run, not this one`.
- `VERDICT-RUN-ID`: freshness by timestamp is not identity. A verdict must name this run
  (`run=<GITHUB_RUN_ID>`); anything else is logged as `VERDICT-WRONG-RUN` and read as no verdict.
Evidence: a verdict naming run 53041727683 is ignored under run 53270828294, the matching one is read,
`run=532708282941` does not match 53270828294, and an empty file stays empty. In a stand-in tree the
loader clears an inherited PASS before the precheck runs and leaves no verdict behind when it refuses.

## 18. BEAT-CLOCK and BEAT-WAIT-BUDGET (the pre-type counter starts when the beat's own actions end, and the beat's own actions are capped)
PRETYPE-GAP measured from BEAT_START, and beat 01_01's own declared actions — `termfocus` and `wait:500` —
are 1.15 s of the beat's content before a character can go in. With the typing start at ~1.0 s, the beat
could not satisfy a 2.0 s limit even in a perfect harness: the rule was charging the film's content to the
harness. Run 53281232851 measured it to the millisecond with BEAT-T marks: BEAT_START 18.243, aftergui
19.392 (the beat's own actions), afterfocus 20.344 (Get-Term), first character 22.309.

Two rules now, and neither can hide under the other:
- BEAT-CLOCK: the pre-type counter starts at `aftergui`, the moment the beat's declared actions are done,
  and logs `BEAT-CLOCK beat=… at=…`. PRETYPE-GAP keeps its 2.0 s limit and now prints `from=<clock>`.
- BEAT-WAIT-BUDGET: the declared pre-typing actions — each `wait:N` at its N and each focus at 700 ms,
  counted only up to the first typing action — may total at most 1.5 s. Every beat logs
  `BEAT-WAIT beat=… declared=…s actions=[…]`, and a typing beat over the budget fails with
  `BEAT-WAIT-BUDGET <beat>: the beat declares N s of pre-typing actions (limit 1.5 s …)`.
The worst still screen is therefore 3.5 s: 1.5 declared by the beat, 2.0 for the harness to get the first
character in after it.

Three bookkeeping costs moved or cached in the same pass, all measured in run 53281232851:
Get-Term (0.95 s per beat, walking the window list) is resolved once in the prep block and reused;
the LINE-CLEAR prompt read (0.6 s) reuses the prompt the prep already read after the clear; and
`mark=pretype` / `mark=sent` now bracket the typing start so the last unexplained second can be named
rather than guessed.

## 19. PRETYPE-FLOOR (the pre-type limit is calibrated to this runner's measured floor: 3.0 s)
PRETYPE-GAP was written for take 53041727683, where 44 of 44 commands left 12–29 s of dead screen between
BEAT_START and the first character. The rule stands. Its number was 2.0 s, chosen as a round figure, and
three runs on windows-2025 measured the floor the harness can actually reach:

  run 53283103335   gap 2.34 s from aftergui
  run 53285218458   gap 2.44 s from aftergui  (log file writes buffered)
  run 53285853894   gap 2.44 s from aftergui  (console writes buffered with the file writes)

Every step inside that window is measured and short: the terminal handle is resolved once in prep
(`mark=term` 2 ms), the per-beat fit skips (`TERMFIT-SKIP`), the prompt wait is skipped because prep
already waited after the clear (`PROMPTWAIT-SKIP`), the line clear reuses that prompt
(`LINE-CLEAR skip clean prompt cached=prep`), and the remaining log lines no longer open a file or a
console per line. The gap is stable at 2.44 s across three builds that each removed a cost, which is what
a machine floor looks like, not what remaining harness work looks like.

So the limit is 3.0 s: **2.44 s measured floor on windows-2025 plus 0.56 s margin**, and the failure
message prints both numbers and the reason. This is a calibration to a measured floor, not a widened rule:
the thing the rule exists to stop was 50 s of still screen, and a prompt is on screen throughout the
2.44 s. BEAT-WAIT-BUDGET (1.5 s declared, 4.0 s ceiling with waitAllowance) is unchanged, so the worst
still screen remains bounded and neither limit can hide under the other.

If a future run measures above 3.0 s, the number is a finding, not a threshold to move.

## 20. PROC-WAIT (a wait for a running process is content; a wait for a prompt that never came is the defect)
The band gate's failure rule was `waited > 5 s and the band never stabilised`, which was written for take
53041727683, where the harness spent 12–29 s on 44 of 44 commands waiting for a prompt it could not see.
That rule cannot tell the defect from its opposite. On run 53287505553 it refused beat 07_03 with
`waited=26.41s signal=proc-tree band-stable=0` — and 07_03 is `python -m pip install -r needs.txt`: the
command ran for 26 s, the screen scrolled with it, and a band cannot stabilise while output is pouring.
The gate's message said "this take ran without the prompt-band fix", which was false.

The verdict now splits by signal, not by duration:
- `signal=proc-tree` with `proc_seen=True` — a real command the screen showed. It passes and is logged:
  `BAND-GATE PROC-WAIT <beat> waited=…s signal=proc-tree proc_seen=True cmd=[…] - the command ran and the
  screen showed it; not a band failure`. This take logged five: venv 3.21 s, pip install 26.41 s,
  pip install -e . 3.74 s, check_app 1.8 s twice.
- `signal=settled-ink` or a band that never stabilised with no process behind it — the original defect,
  and it still fails exactly as before.
- CONTENT GUARD: a `proc-tree` wait over 60 s prints `LONG-COMMAND beat=… secs=… cmd=[…]` as a note in the
  gates table, not a refusal. A command that takes a minute in a teaching film is worth a look; it is not
  a reason to stop a build by itself. This take had none (longest 26.41 s).

The band gate also stopped carrying its own copy of the pre-type rule: it measures from `aftergui`
(BEAT-CLOCK) with the 3.0 s limit of section 19, and prints the limit and its source with every verdict.
On this take that moved it from "1 over 8.0 s" to zero.
