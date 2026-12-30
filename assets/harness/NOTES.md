# Capture harness notes

Postmortem findings, not style rules. Each line cost a run.

## Every operation has one implementation

Four failures on the night of 29-30 December came from the second copy of something, and none of
them came from the first:

- CMD-END-WAIT existed twice; the band-settle fix landed in one copy and the other kept throwing.
- the open-no-save rule existed twice; one copy was fixed, the run still failed in the other.
- TYPEAT-UNSAVED existed twice; same split.
- the save existed twice: one branch typed a backslash path into the Save As dialog, the other a
  forward-slash path. Fixing the reachable one left the unreachable one to be found later, and the
  promote that made it unreachable is what made 12/2 fail with bytes=-1.

When you change a gate, grep the file for the other copies before you push. When you make a branch
unreachable, delete it in the same change: dead code is the next person's live bug.
