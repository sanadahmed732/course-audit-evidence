# Where the l18-20 capture died (run 49123218606)

Job: https://github.com/sanadahmed732/course-audit-evidence/actions/runs/49123218606 (succeeded, 2m08s).
Same job captured l14's sqlite half and all of l13 cleanly, so the capture machinery itself works.

## Symptom

The l18-20 step ends in the middle of the interactive sqlite session. In the job log, after the
prompt echo `.read 03.sql` there is nothing: no output rows, no `.quit`, no `=== end of transcript ===`,
no `[raw written]` / `[rendered written]` lines, and no `---- rendered transcript for l18-20:` section.
The next log line belongs to the job's post-step.

Last transcript line that exists:

    SQLite-3.55 memory-> .read 03.sql

What completed before it, in full:

    .read 00.sql    (no output)
    .read 01.sql    name / n / qty header, then: Other 0, Same name 2 7
    .read 02.sql    id / name / n / qty header, then 3 rows: 1 Same name 1 2, 2 Same name 1 5, 3 Other 0
    .read 03.sql    <- died here

## What this means

- 18-20 is NOT captured. The partial text stops mid-session and must not be used as evidence.
- The unknown is 03.sql's own output. Nothing in the log says whether 03.sql errored, hung, or
  produced rows that the capture could not survive.
- l13 and l14 in the same job are unaffected: both have complete rendered sections.

## What the next run should do

1. Re-run the batch for 14 and 18-20 with psql installed (see `get-pgsql.ps1`).
2. In `conpty-capture.py`, wrap the per-line read/drain in try/except and, on any exception, write
   what has been collected so far and print a loud marker such as
   `[capture aborted at line N: <exception>]`, so the next failure names itself instead of
   ending the step silently.
3. Print `[raw written]` immediately after every session, before any post-processing, so a partial
   session still leaves a readable file behind.
4. Do not infer 03.sql's output. Read it from the fixtures in the repo or re-run it on its own.
