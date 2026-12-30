# Change log — Lecture 41, Part One film

## v1 — 2026-12-30

Built from capture run 52807354082 (84/84 beats, PASS) and the frame set `lec41-pages-dff32d95`.

- **Composite:** the recording is placed only where the frame carries a hole (48 of 84 segments).
  Twelve pages have no hole and are shown as slides with the voice alone; the first build pasted the
  terminal over all twelve, 151.7 s of film showing a page the lesson does not show.
- **Timeline:** the picture waits for the voice — 58 holds, longest 3.94 s. Nothing is re-timed and
  no clip is cut.
- **Tail:** two segments were truncated by `overlay=shortest=1` where the take's video ends; the
  clip's last frame is now cloned (`tpad` to span+hold). 26.1 s of picture recovered; the film is
  1068.920 s against a 1068.874 s plan.
- **Audio:** narration generated from the 84 cue texts, placed on the held timeline, 0 overlaps,
  60 overflows printed. Loudness normalised to -16 LUFS then limited, measured on the encoded file:
  -16.88 LUFS, true peak -2.04 dBTP.
- **Subtitles:** generated from the same cue texts and the same timeline (84 cues, 1068.874 s).
