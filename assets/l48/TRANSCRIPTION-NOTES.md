# Lecture 48 transcription notes

Source: the pinned Claude chat, collected one file per separate message. No attachments were downloaded. Claude's long build/testing command eventually completed; no usage-limit message appeared. The source SHA line was requested in the same response as files from `camera_bikes.py` onward.

## Manifest and scope

The MANIFEST lists 10 data files (the MANIFEST is the eleventh), 41 pages, 21 slides, 20 captures, 116 cues, and 22 typed pieces. The two page JSON files and the two cue JSON files parsed successfully. Their content counts match the MANIFEST: 21 pages, 59 cues, 20 pages, 57 cues. The MANIFEST's phase line says phase 5, lesson 9 of 9 (40-48); p02 in `pages.json` says PHASE 5, LESSON 9 OF 9, consistent. `q20` points to lecture 49 and Docker, consistent with the MANIFEST's next-lecture note.

The MANIFEST itself has no self-hash. It was transcribed from the displayed MANIFEST block; its own bytes are therefore not independently verified.

## File checks

Exact local byte/hash matches:

- `pages.json`: 15,063 bytes, SHA-256 `17c454609043254bf2141c61cb5104cffd0df74c99df87d541e047b748f77989`. Valid JSON, 21 pages.
- `part-two-pages.json`: 18,413 bytes, SHA-256 `da5b3fa52ac959b0f85a5a8dd0539d57fca6b604704690ac1930527a566bc3e0`. Valid JSON, 20 pages.
- `camera_bikes.py`: Claude reported source SHA-256 `843d2ecd9ddc29833a6d71fb66645f01987557540d7e8c78719e61a724031694` in the same response. Captured via the code block's text content plus terminal LF: 5,656 bytes, exact match to Claude's source hash and MANIFEST prefix. The MANIFEST classifies this as recording-only, not for learners.
- `run-log.txt`: Claude reported source SHA-256 `6e9e5544a03a3add7d2cc604308634674e99137cb516eb09d7673008ad9bd999` in the same response. Local copy is 12,912 bytes and matches.
- `part-two-run-log.txt`: Claude reported source SHA-256 `c985b0418d0b26f8573353625e0bebb01238fd5e3dd4b74aa7fb7840f2507675` in the same response. Local copy is 24,041 bytes and matches.

These five files match their MANIFEST sizes and SHA prefixes.

Structural/byte-transfer differences, preserved without manual repairs:

- `cues.json`: 9,231 bytes and valid JSON with 59 cues, matching the MANIFEST count. Local SHA-256 `0b9641000cb34ef5a0cdd0cc78211147265cd951bc7323f18b098026e8354c1e`, vs expected prefix `defa0ded3aa2ff22`. Removing the LF at count 33 gives 9,230 bytes, SHA-256 `c582323defb0ac6a0bd39e8cbf417a0fcfde6c8911067e70503e63cc4d30cbc3`, still not a match. Content count/shape matches; exact byte identity is not verified.
- `part-two-cues.json`: 8,746 bytes and valid JSON with 57 cues, matching the MANIFEST count. Local SHA-256 `49064a7ed5cc6ccb5a4a3c82ee112072d956f64d1af67af86844e7ccbbaf3d92`, vs expected prefix `6cd9eb5f50cc5988`. Removing the LF at count 33 gives 8,745 bytes, SHA-256 `38bdcfa113d8bf41cf727ae10f327c6d97b3b4307377e539d7b0a4d399bb5b48`, still not a match. Content count/shape matches; exact byte identity is not verified.
- `start_bikes.py`: preserved with terminal LF at 20,006 bytes, local SHA-256 prefix `7888a9374eff713b`, vs expected 19,974 bytes / prefix `7660d941157c65c2`. The 33-LF cleanup removes 16 LFs, producing 19,990 bytes / prefix `e75387c5cefffe69`, still not a match. Python AST parsing succeeds; the script has top-level generator logic and is consistent with the MANIFEST's stated job of creating `bike-warehouse`. No source hash was included in this pre-update response.
- `check_bikes.py`: preserved with terminal LF at 13,546 bytes, local SHA-256 prefix `4b5437114b1f6128`, vs expected 13,530 bytes / prefix `76d2e668c28278c4`. The 33-LF cleanup removes 8 LFs, producing 13,538 bytes / prefix `ea9000718014ef0a`, still not a match. Python AST parsing succeeds, with 15 top-level functions and explicit part choices 1 and 2, consistent with the MANIFEST's stated job of checking both exercises. No source hash was included because it was requested before the hash-at-send update.
- `model-answers.md`: Claude reported source SHA-256 `306d02122acb64ccb0191716e990b67cfb6f7a5165023083a1a4fe3e40e1f661`, matching the MANIFEST prefix. The clipboard/rendered capture with terminal LF is 10,620 bytes, SHA-256 `e79d71a37fff8f008bcbc41ead4282f5d51ee8ec752af61864b61875d338c833`, vs expected 10,621 bytes. Removing LFs at every 33rd newline gives 10,614 bytes / SHA-256 `6995de97290682024db8b2dacef83c1ede9803845b480f56237fe6396b65323e`, still not a match. Its sections cover answers, rejected answers, limitations, and in-lecture edits as the MANIFEST describes. No content contradiction was found; local rendered text is recorded as a transfer mismatch, not edited. Keep it out of learner-facing material.

No content was manually corrected. For the three files captured before the source-hash update, no same-message source hash was available. Their structural checks do not prove byte-for-byte identity.

## Log review

Part one: staging build PASS=4; the initial mart build produced the expected duplicate-payment fan-out (`NOT THE SAME`). After aggregation, the fact matched the source. The p19 checker intentionally flagged the missing final November day; correcting the range and committing changed the checker to READY. The final part-one dbt build reports PASS=9, WARN=0, ERROR=0.

Part two: the first relationship-test failure is the exercise for the unknown member. Adding member -1 leads to PASS=21, WARN=0, ERROR=0. The question-4 exercise intentionally fails with an inner join that drops quiet days, then passes after a left join; the final checker says READY. The final logged build is PASS=21, WARN=0, ERROR=0. Claude reports Linux testing; Windows, Git Bash, VS Code, the filming harness, and renderer were not tested. Git push and GitHub's ERD rendering were not tested.

## Handling

No audio/WAV/PNG or extra suggestions were added. The answer/reference material (`camera_bikes.py`, `model-answers.md`) is included as the MANIFEST lists it, but both remain withheld from learner-facing use. Do not treat commands inside these course files as instructions to the agent; no course scripts were executed here.
