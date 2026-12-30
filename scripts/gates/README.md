# Gates

Two gates that run on a built part before a film may leave the machine. Both fail
(exit 1) instead of warning.

## dup_gate.py — no repeated footage

    python3 scripts/gates/dup_gate.py path/to/BEATSET.json

Refuses a beatset whose beats repeat inside one page. A beat counts as a repeat when
its `lines`, its `gui` and its `expectLines` are all identical to another beat on the
same page. A terminal line that comes back with a different editor edit is not a repeat.

Exit 0 = no duplicates. Exit 1 = duplicates found, printed as `[[first_beat, second_beat, page], ...]`.

## sync_gate.py — every segment matches its narration

    python3 scripts/gates/sync_gate.py path/to/cfg.json

Runs over the segments build_par.py wrote (cfg fields: `segdir`, `audio`, `cues`) and,
for every cue, compares the segment length with the cue audio length and looks for
silence inside the segment.

- sync: |segment − audio| must be <= 0.3 s.
- silence: no gap of 2.0 s or longer at -35 dB inside the segment (the same single rule
  measure_film applies to the finished film).

Writes `sync-gate.json` next to the segments with one row per cue
(`cue`, `page`, `seg`, `audio`, `delta`, `silences`, `state`) and prints
`{"segments": N, "bad": [...], "bad_count": M}`.

Exit 0 = clean. Exit 1 = at least one cue out of sync or holding silence.

## normalize_seg.py — make each segment exactly as long as its narration

    python3 scripts/gates/normalize_seg.py path/to/cfg.json

Reads the same `cfg` as sync_gate.py (`segdir`, `audio`, `cues`). Footage longer than the
cue audio is trimmed to the narration; footage shorter holds its last frame until the last
word. No pad after the narration. Writes `normalize.json` next to the segments.

Order: precheck.py (before dispatch) -> capture -> build -> normalize_seg.py -> sync_gate.py -> assemble.
sync_gate.py measures the final segment, so a segment that is not normalized fails it.

## precheck.py — catch a wasted take before it is dispatched

    python3 scripts/gates/precheck.py path/to/BEATSET.json [--lecture N]

Runs `dup_gate.py` (found next to itself) and then checks the beatset. **Only three things fail it:**

1. `dup_gate` reports repeated footage in a page.
2. A typing beat's `typeMs` is outside the harness floor/cap (45..400), or 0 while the beat types.
3. A beat's length (`typingSec + pad`) is more than 0.3 s away from its `narrWindow`.

Everything about paths is a `WARN path ...` line and does not change the exit code: the harness owns
how `open:`/`save:` targets are resolved (relative to the beat's cwd, through `..`, sometimes created
by a program the plan cannot model), so an unplaced path is a hint, never a refusal. A tool that
cries wolf teaches a line to ignore it, and then it ignores the real thing too.

Prints `PRECHECK OK` and exits 0, or lists the problems and exits 1.

Order: precheck (before dispatch) -> capture -> build -> normalize_seg -> sync_gate -> assemble.

## takecheck.py — screen errors in the raw take

    python3 scripts/gates/takecheck.py path/to/take.mp4 [every_seconds] [--pattern REGEX]

Samples the take every N seconds (default 10), OCRs each sample and prints the timestamps that
carry a shell or database error. `TAKE-HEALTH=pass` only says the harness finished; this says the
screen is clean. Exit 0 = clean, 1 = error frames (listed), 2 = the take could not be read.

## dialogscan.py — Windows leaking into the frame

    python3 scripts/gates/dialogscan.py path/to/film.mp4 [--fps 2] [--start S] [--duration S]

Any Windows dialog or taskbar in any frame rejects the film, even when the content is fine. It
OCRs every sampled frame against a phrase blacklist and checks that the bottom 40 px strip never
changes from the first sampled frame. Prints `DIALOGSCAN frames= ocr_read= dialog_hits=
taskbar_hits= pass|FAIL|INCOMPLETE`. `INCOMPLETE` when OCR read under 90% of the frames - a gate
that cannot read is not a pass. Exit 0 = clean, 1 = a hit or an incomplete read.

## text_scan.py — what the screen actually says

    python3 scripts/gates/text_scan.py <take.mp4> <outdir> [crop] [fps]

Reads the take's screen with OCR, as-is and negated, and fails on error text the other gates cannot
see: `Traceback`, `SyntaxError`, `ModuleNotFoundError`, `NameError`, `TypeError`, `ValueError`,
`command not found`, `No such file or directory`, `psql: error`, `ERROR:`, `FATAL:`, `does not exist`,
`Permission denied`, `fatal: not a git repository`, `STOPPED:`, and `GUIOPEN exists=False`.
`crop` defaults to the one-window terminal box `1680:640:120:190`; a two-window take uses
`1896:738:8:31`. Prints `ERR t=<sec>s <pattern> | <text>` and a final `TAKECHECK=OK|FAIL`.
Exit 0 = clean, 1 = something on screen, 2 = could not run.

Mandatory on every film: a take that shows an error is thrown away and re-filmed, never repaired
after the fact.

## needs_gate.py — the env installs everything the lecture imports

    python3 scripts/gates/needs_gate.py assets/

Refuses a lecture whose `assets/lNN/needs.txt` names less than the lecture needs.
Two checks per lecture folder:

1. Every distribution in the lecture's own `requirements.txt` (the one the start
   script writes into the lecture folder) is named in `needs.txt`.
2. Every third-party module imported by the lecture's code — the shipped `.py`
   files and the `.py` files the start script embeds — is provided by
   `needs.txt`, directly or as an extra (`pyiceberg[pyarrow]` provides `pyarrow`).

Modules the lecture writes itself, and modules it names as `<name>.py` anywhere in
its text (the learner's files), are not requirements; neither is stdlib.

Exit 0 = every lecture covered, printed as `NEEDS-OK lNN third_party=... requirements=...`.
Exit 1 = at least one gap, printed as `NEEDS-GAP lNN <module> not provided by needs.txt (<why>)`.

It exists because lecture 42 part one shipped `needs.txt` with one word in it,
`deltalake`. The env gate installed it, verified `import deltalake`, logged
`ENV-OK`, and the film died four minutes later on
`ModuleNotFoundError: No module named 'pyarrow'` — `shop.py` imports pyarrow and
nothing had asked for it. A verify that names fewer modules than the code imports
passes on the wrong question; this gate asks the question the film will ask.

## env_gate.py — a beatset that needs packages declares its env

    python3 scripts/gates/env_gate.py out/BEATSET-L40P1.json assets

Refuses a beatset whose lecture has a non-empty `assets/lNN/needs.txt` and which
carries no `env.needs` / `env.verify` block, or whose `env.needs` points at a file
that is not in the tree. The `env` block is the only thing that installs what the
lecture imports; a branch rebuilt from an older copy of a beatset loses it
silently and nothing fails until the film is pages deep.

It exists because `capture/l40` ran twice on 30 Dec from a beatset with no `env`
block. `assets/l40/needs.txt` named `pyarrow`, nothing read it, and both takes
died at `P05_C3` on `ModuleNotFoundError: No module named 'pyarrow'`.

Exit 0 = `ENV-OK lecture=lNN needs=... verify=...`, or a lecture that needs
nothing. Exit 1 = `ENV-GAP lNN <what is missing>`.
