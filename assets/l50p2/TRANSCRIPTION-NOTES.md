# Lecture 50 transcription notes

Source: the pinned Claude course conversation specified for this task. Each listed file was requested in a separate response, with a same-response SHA-256. The captured `MANIFEST` matches its returned SHA-256 exactly. Ten data files are included with it below.

## File checks

| File | Captured bytes | Result |
|---|---:|---|
| `pages.json` | 13,456 | Exact local/source/MANIFEST match. JSON parses; 19 pages. |
| `cues.json` | 7,898 | Exact local/source/MANIFEST match. JSON parses; 52 cues. |
| `part-two-pages.json` | 12,115 | Exact local/source/MANIFEST match. JSON parses; 18 pages. |
| `part-two-cues.json` | 7,381 | Exact local/source/MANIFEST match. JSON parses; 50 cues. |
| `start_stack.py` | 8,970 | Exact local/source/MANIFEST match. AST parse passed; not executed. |
| `check_stack.py` | 10,743 | Exact local/source/MANIFEST match. AST parse passed; not executed. |
| `camera_stack.py` | 2,938 | Exact local/source/MANIFEST match. AST parse passed; not executed. Recording-only; not for learners. |
| `model-answers.md` | 7,001 | `content-diff`. Claude's same-response source hash matches the MANIFEST prefix, but the exact captured code-block text does not match the source hash or listed size. Preserved unchanged; held back from learners. |
| `run-log.txt` | 8,000 | `content-diff`. Claude's same-response source hash matches the MANIFEST prefix, but the exact captured code-block text does not match the source hash or listed size. Preserved unchanged. |
| `part-two-run-log.txt` | 8,616 | `content-diff`. Claude's same-response source hash matches the MANIFEST prefix, but the exact captured code-block text does not match the source hash or listed size. Preserved unchanged. |

The three `content-diff` files were not edited, padded, trimmed, or otherwise changed to make their hashes match. On 2026-12-26, Claude's response for `model-answers.md` suggested changing the file ending to force a hash match; that suggestion was rejected and no change was made.

## Scope and test caveats recorded in the MANIFEST

The MANIFEST says the tests ran on Linux using stand-in images because Docker Hub was unreachable. It lists the Docker Hub images themselves, Docker Desktop, WSL, Windows, Git Bash, VS Code, the filming harness, renderer, and Windows `psql` on port 5433 as not tested. Treat the logs as stand-in test evidence, not proof that those production environments were verified.

The lesson files include volume-removal examples and off-camera retake notes. No command from the package was run on any device.

## Holdback

`camera_stack.py` is recording-only. `model-answers.md` contains answer/reference material. Neither is learner-facing.
