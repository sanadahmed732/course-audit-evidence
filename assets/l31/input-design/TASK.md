# Shop design: the task

The refunds need a pipeline too. You design it first, on paper, and you write its load only after that.

What we know
- shop.refunds gets a line each time something happens to a refund: asked, and later paid or rejected. The last line of a refund is the one that is true.
  written_at is when the app wrote the line. refunded_at is the day on which the customer asked, and it stays the same in all the lines of a refund.
- shop.visits gets a line for each page that somebody opens. A line never changes after that.
- shop.drivers has a changed_at, and the app deletes a driver who leaves.
- shop.stock changes all day, and it has no date.
- The copy of the refunds arrives at 23:00. The owner opens the report at 10:00 in the morning.
- What the tables look like tonight: psql -d design -f refundfacts.sql

All your files are here already. Open them, write in them and save them. You make no new file.

Part one: refundsteps.csv, refundloads.csv and refunddesign.md
- refundsteps.csv: 8 jobs. In step, write where each one belongs: extract, transform or load.
- refundloads.csv: table,pattern,watermark,why. One line for each table: reasons, drivers, stock, refunds and visits.
  pattern is full or incremental. watermark is a column of the table for incremental, and it stays empty for full.
  why is a short sentence with no comma. Try it with: python plan.py refundloads.csv
- refunddesign.md: one line for each name, as in design.md: a dash, the name, a colon and the value. Use these 5 names:
  - source: the schema that we read
  - target: the schema that we write
  - runs: every night, and the time, written like this: every night at 21:15
  - in_config: what we may want to change without touching the code
  - not_in_config: what never goes into that file, and where it stays
- Commit everything in Git. Then ask the checker: python ../check_design.py --part 1

Part two: refunddesign.md and refundload.sql
- refunddesign.md gets 6 more lines. Write them before the SQL:
  - watermark: which value we remember, and from which column
  - watermark_moves: when it moves
  - quiet_night: what happens to it in a night with no new lines
  - checkpoint: how the first load goes on after it breaks
  - after_a_failure: what is in the target after a night that broke
  - not_seen: what this pattern never sees
- refundload.sql: the incremental load of the refunds, in one file.
  It reads the watermark of refunds from control.watermarks. It takes from shop.refunds only the lines that were written after it.
  It writes them into report.refunds: one row for each refund, with the status and the amount of its last line.
  It moves the watermark. All of that is one transaction, from BEGIN to COMMIT.
  Try it twice: psql -d design -v ON_ERROR_STOP=1 -f refundload.sql
- The checker plays eight nights with your file, one after the other: also a quiet night, and a night that breaks.
- Commit everything in Git. Then ask the checker: python ../check_design.py --part 2
