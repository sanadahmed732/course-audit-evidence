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
- silence: no gap longer than 0.5 s at -40 dB inside the segment.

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

Runs `dup_gate.py` and then checks the beatset itself: every typing beat's `typeMs` inside the
harness floor/cap (45..400); the beat's length (`typingSec + pad`) against its `narrWindow` within
0.3 s; every `open:`/`save:` target's directory accounted for by the prestage, the declares or the
scaffold (a missing directory means VS Code cannot save and the beat dies with SAVE-FAILED); and
absolute on-screen paths that nothing in the plan creates (the dry run refuses those).

Prints `PRECHECK OK` and exits 0, or lists the problems and exits 1.

Order: precheck (before dispatch) -> capture -> build -> normalize_seg -> sync_gate -> assemble.
