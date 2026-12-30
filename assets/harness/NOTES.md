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

## A verdict you cannot prove is not a verdict

TAKE-HEALTH was computed, printed twice, and ignored: the loader reads TAKE-VERDICT and nothing
else, and nothing in the harness threw on health=fail. Its only assertion about the clip was that
the file existed and was not zero bytes, while out/ is committed to the branch and the take's name
does not carry the run - so a clip from another lecture could stand in for this take.

The honest sentence is not "no verdict depended on it". It is: no verdict depended on it because
every take that reached the line had encoded its own footage in that run, which is an argument from
circumstance, and the code could not have proven it. When the evidence is an argument from
circumstance, fix the code instead of the argument. The take is deleted before the encode now, and
the verdict carries the clip's hash, its length and the recording's length.

## A mismatch is a finding, never a reason to soften the check (Main, 30 Dec)

When a new check fails a take we wanted to pass, the pressure arrives immediately: relax the check,
re-run, get the green. That is how a gate becomes a comment.

- A `PAGE-EXPECT-MISMATCH`, a `FAILS-BY-DESIGN-MISSING`, a `COMMAND-EXIT-NONZERO` is a **finding**.
- The fix is the beat's text or the page's, **never the check**.
- The only legitimate change to a gate is one that makes it **stricter**.

Two checks reading the same tee'd session log is one mechanism doing two jobs, not two copies of a
mechanism. Prefer that shape: same source, same comparison, more questions asked of it.
