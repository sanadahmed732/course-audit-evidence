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
