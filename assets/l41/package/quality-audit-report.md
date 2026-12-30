# تقرير الجودة — المحاضرة 41، الجزء الأول

رقم المحاضرة: 41 · إصدار: 1 (الجزء الأول) · التاريخ: 2026-12-30

هذا التقرير مكتوب بالشكل الذي يقرأه `band-check.py` (§10)، وكل رقم فيه مقيس على الملف المذكور
بجانبه. ما لم يُقس لم يُكتب.

## مراجع (curriculum references)

- تسلسل المنهج: المحاضرة 41 تتبع 40 وتسبق 42؛ بيانات الاعتماد من `assets/l41/needs.txt`.
- دليل الأدلة: `sessions/GUI-L41P1/52807354082.log` (سجل الجلسة للقطة الناجحة).

## نتيجة كل بوابة (بوابات المراجعة)

| Check | Status | Evidence | Issue | Correction | Retest |
|---|---|---|---|---|---|
| BEATSET-TEXT (check-beatset-text.py) | PASS | assets/l41/manifest.json | none | none | PASS after every change |
| env / needs gate | PASS | assets/l41/needs.txt | env block missing on an earlier master | re-applied `env` before dispatch | ENV-OK on the take |
| capture take 52807354082 | PASS 84/84 | sessions/GUI-L41P1/52807354082.log | none | none | not re-run |
| hole composite (per frame) | PASS | assets/l41/manifest.json | recording pasted on 12 no-hole pages in the first build | hole measured per frame, slide-only pages | 1,698 px vs 1,070,985 px, both ways |
| segment length (tail clone) | PASS | assets/l41/manifest.json | two segments truncated 26.1 s at the take's end | tpad clones the last frame | 1068.92 s against 1068.874 s plan |
| loudness ceiling | PASS | assets/l41/QUALITY-REPORT.md | true peak -0.79 dBTP after AAC | limiter 0.75 after the encode | -2.04 dBTP measured on the file |
| narration overlap | PASS | assets/l41/manifest.json | 58 pairs overlapped in the first mux | picture waits for the voice | 0 overlaps, 84 clips |

## أدلة التحقق (verification evidence)

TESTED — capture verdict and beat count — sessions/GUI-L41P1/52807354082.log

TESTED — film measurements and segment map — assets/l41/manifest.json

TESTED — delivery band inputs — assets/l41/QUALITY-REPORT.md

## الأخطاء التي وُجدت (defects found)

1. A terminal pasted over twelve no-hole pages in the first composite: 151.7 s of film showed a page the lesson does not show.
2. Two segments truncated at the take's end by `overlay=shortest=1`: 26.1 s of picture lost.
3. True peak above the ceiling after AAC encode.
4. Narration overlapping itself in the first mux (58 pairs).

## التصحيح (corrections made)

1. The hole is measured on every frame; a frame with no hole gets the slide and the voice, and a page mixed across its cues refuses the build.
2. The clip's last frame is cloned (`tpad` to span+hold) so a segment keeps its planned length.
3. A limiter pass after the encode, measured on the encoded file.
4. Clips are placed on the held timeline; the mux refuses an overlap and prints every overflow.

## إعادة الاختبار (retest results)

- Picture: 1068.92 s against a 1068.874 s plan; 84 segments, 48 with recording, 36 slide-only; 58 holds, longest 3.94 s.
- Audio: -16.88 LUFS, true peak -2.04 dBTP, 0 overlaps, 84 clips placed.
- Pixels: p01-c1 differs from its source by 1,698 px of 1,077,521 (encoder noise); p06-c1 by 1,070,985 px (the recording is there).

## مراجعة المبتدئ (beginner-viewer review)

NOT TESTED — watching the film whole as a learner has not been performed; it is a human review and no document field can supply it.

## حالة الفيديو والصوت (video and audio review state)

- الفيديو: 1920×1080, 25 fps, h264, 1068.920 s, md5 64d579f23193cda9f9717e0cdf8ab9c5.
- الصوت: aac 192k, -16.88 LUFS, true peak -2.04 dBTP, narration generated (not recorded), 84 clips.

## القيود المتبقية (remaining limitations)

- Five beats were never read back on the take: P07_C3, P10_C3, P16_C1, P20_C3, P21_C3.
- The capture has no audio; the film's sound is entirely generated narration.
- No subtitles in this package.
- The package directory (`assets/l41/package/`) does not exist yet, and the film itself is not in the repository by design — it goes to Mega and this manifest carries its measurements and reference.

## قرار الاعتماد (final approval decision)

NOT TESTED — no approval decision has been taken. The film has passed every pipeline gate and has not been approved for delivery.
