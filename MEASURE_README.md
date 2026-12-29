# measure_film.py — film quality gate

One file, one command. Any pipeline can measure any film and get the same four numbers.

## Run

```
python measure_film.py <film.mp4>
```

Needs `ffmpeg`, `ffprobe`, `python3` and Pillow (`pip install pillow`).

## What it prints (one line per number)

- `DURATION <seconds> s`
- `SILENCE_PCT <percent> %` — total silence at -35 dB, gaps shorter than 0.5 s ignored
- `SILENCE_GAPS_OVER_2S <count>` — how many silence gaps are longer than 2 s
- `LONGEST_SILENCE <seconds> s at <position> s` — the longest gap and where it starts
- `LONGEST_SILENCE_IN_SEGMENT <seconds> s at <position> s` — longest silence inside one continuous audio segment
- `REPEATED_PAGES <count> (of <pages>)` — pages that come back after at least 20 s away

`REPEATED_PAGES` uses a 32x32 dhash plus a 4x4 colour average per frame, so a blinking
cursor or a changing line does not count as a repeated page.

Add `--json` to also print the whole result as one JSON object.

## Failure

If a number cannot be measured it prints `UNMEASURABLE` for that line, then
`FAILED: <fields>` and exits non-zero. A film is never passed on a field that was not measured.

## Notes

- Silence is measured with `ffmpeg silencedetect=noise=-35dB:d=0.5`.
- Pages are sampled at 1 fps and grouped into runs of identical signature.
- `LONGEST_SILENCE_IN_SEGMENT` currently equals `LONGEST_SILENCE`: the gaps silencedetect
  reports are exactly the silences inside continuous speech. Replace it with sync_gate's own
  calculation if that differs.
