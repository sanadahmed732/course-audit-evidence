# Transcription notes, lecture 47

Built from one-file-at-a-time messages in the pinned Claude chat. Compared each copied file with the sizes and SHA-256 prefixes in the MANIFEST. For mismatches, tried removing the extra LF at every 33rd newline counted from the start of that file's code block and checked SHA again. Only exact matches were normalized in the package.

Verified MANIFEST matches:

- `pages.json`: direct text plus terminal LF matches, 16,496 bytes, prefix `45ab6848e225c14b`.
- `cues.json`: removed LF at newline counts 33 and 66; now 9,998 bytes, prefix `7f3e969cc1cb7906`.
- `part-two-pages.json`: direct text plus terminal LF matches, 14,424 bytes, prefix `e277d316311080c5`.
- `part-two-cues.json`: removed LF at newline count 33; now 8,601 bytes, prefix `5d2210134a3d21c6`.

These six files remain `content-diff`; their transcribed text plus terminal LF is preserved, with no manual fixes:

- `start_grow.py`: 15,050 vs 15,029 expected, actual prefix `6949cc698e3bf855`. After 33-LF normalization: 15,039 bytes, prefix `ec4cdad1152fab67`, still not a match.
- `check_grow.py`: 11,831 vs 11,819 expected, actual prefix `98b87a1a81cac9b3`. After normalization: 11,825 bytes, prefix `12020a9c9d9d72d3`, still not a match.
- `camera_grow.py`: 3,061 vs 3,057 expected, actual prefix `414aa5b035c23e3c`. After normalization: 3,059 bytes, prefix `da0b6176b70c03ee`, still not a match.
- `model-answers.md`: 6,971 vs 6,965 expected, actual prefix `c5396fc7fa533bfc`. After normalization: 6,968 bytes, prefix `39a2d26ac2f3a362`, still not a match. Reference-only file; do not distribute to learners.
- `run-log.txt`: 15,592 vs 15,570 expected, actual prefix `2f153d64fc28221f`. After normalization: 15,581 bytes, prefix `3d37a6f31f1aa7c7`, still not a match.
- `part-two-run-log.txt`: 15,484 vs 15,464 expected, actual prefix `5d57576e018f3b4d`. After normalization: 15,474 bytes, prefix `e8562cd6f409a2f1`, still not a match.

Internal inconsistency preserved: `pages.json` p02 labels the lesson as phase 5, while the MANIFEST says phase 8, lesson 8 of 9.

Run-log review: the incremental unique-key test intentionally fails after a changed order is loaded, then the subsequent lesson demonstrates correcting the key. The custom checkers also report NOT READY for the deliberately incomplete exercise answers before the learner fixes them; both exercises then finish READY. The final `dbt build --full-refresh` in part two reports PASS=12, WARN=0, ERROR=0; the custom checker reports READY. Claude's MANIFEST states the environment was Linux; Windows, Git Bash, VS Code, harness, and renderer were not tested.

The one-file message format returned each requested file separately. Direct SHA matched for the two page JSON files; the two cue JSON files required the verified 33-LF cleanup. The six remaining mismatches are marked rather than repaired. The MANIFEST itself is the eleventh file and does not list its own hash; this notes file is an added package entry.
