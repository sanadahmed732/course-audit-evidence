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
