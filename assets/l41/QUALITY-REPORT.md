# QUALITY-REPORT — Lecture 41, Part One

Built from the take, the measurements and the frame set. Every number below was measured on the
artefact named beside it, not carried over from an earlier build.

## 1. The film

| fact | value | measured on |
|---|---|---|
| file | `film-l41-held-v2-final.mp4` | the encoded master |
| duration | **1068.920 s** | `ffprobe` |
| bytes | **64,733,363** | `stat` |
| md5 | **64d579f23193cda9f9717e0cdf8ab9c5** | `md5sum` |
| picture | h264, 1920×1080, 25 fps | `ffprobe` |
| audio | aac 192k, **-16.88 LUFS** integrated, **true peak -2.04 dBTP** | `ffmpeg loudnorm` on the encoded file |

The loudness number is the one after the encode, not the one before it: the raw mix measured
-17.95 LUFS / -1.38 dBTP, `loudnorm` to -16 landed at -16.57 / -0.79 because AAC overshoots, and a
limiter at 0.75 brought it to -16.88 / -2.04. The ceiling is met with 0.54 dB of headroom.

## 2. The picture

| fact | value |
|---|---|
| segments | 84, one per beat |
| carrying the recording | **48** |
| slide only (no hole in the frame) | **36** on 12 pages |
| holds | **58**, longest **3.94 s** (p01-c3) |
| total held time | 1068.92 s against a 1068.874 s plan |
| narration clips placed | 84 |
| overlaps | **0** |
| overflows printed | 60 |

A frame with no hole is a page with nothing to capture; the recording is not pasted on it. That was
proved on pixels both ways: p01-c1 (no hole) differs from its source frame by **1,698 px of
1,077,521** (encoder noise) and shows the title slide; p06-c1 (hole) differs by **1,070,985 px** and
shows the terminal.

## 3. The capture behind it

| fact | value |
|---|---|
| run | 52807354082, branch `capture/l41`, cue `GUI-L41P1` |
| verdict | **PASS**, 84/84 beats, 954.50 s |
| clip | md5 `db5a07ba3d48bebf2dd50a066b28c6c6`, 17,064,690 bytes |
| session log | `sessions/GUI-L41P1/52807354082.log` |
| env error lines | 0 |

## 4. What was not measured

Stated plainly, because an unmeasured thing is not a passing thing:

- **Five beats were never read back**: P07_C3, P10_C3, P16_C1, P20_C3, P21_C3 (unseen=5 on the take).
  Their pages were typed and saved; the screen text was not verified.
- **The capture has no audio.** The recording is video only (gdigrab), so the film's audio comes
  entirely from the generated narration. Nothing in the film's sound was recorded live.
- **No subtitles are in the package.** They are a separate artefact and are not in this file.
- **The 26 no-hole pages are shown as slides.** Nothing was captured there, so nothing about them is
  measured beyond the frame itself.

## 5. Known gaps in the package

This report covers the film. The delivery band also requires the package directory, the propagation
manifest and the progress ledger, and those are not produced here:

- `assets/l41/package/` — not present
- `assets/l41/manifest.json` — built from the film and the take (see the file beside this report)
- `PROGRESS.md` — not present

`delivery-band.py main 41` reports `BAND-RESULT CANNOT-MEASURE n=0` until those exist.
