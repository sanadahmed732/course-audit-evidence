# Day report: the task

One small tool, day-report. It reads the orders of one day, leaves the bad ones out,
and reports the good ones by region. You build it in the video, then you finish it alone.

Part one: finish the command, in src/day_report/cli.py
- --config NAME reads another settings file. Without it, the tool reads config.toml.
- When a file is not there, the tool prints one line, No file: NAME, and stops with exit code 1.
- The last line of the log says how it ended, like INFO Kept 7, rejected 2.
- The screen still ends with the two lines Kept and Rejected.

Part two: finish the project, so that a stranger can use it
- --region NAME reports one region only, on the screen and in the report file.
  For a region that is not in the report, the tool prints Unknown region: NAME, and stops
  with exit code 1. The report file from before stays as it was.
- pick_region(table, name) in report.py does that work. It raises ValueError for an unknown region.
- tests/test_report.py tests by_region with numbers you worked out by hand, and one city with no region.
  It also tests pick_region, with a region that is there and with one that is not.
- README.md has one code block with every command: make the environment, install, run, test.
- README.md has a heading, ## Parts. Under it, one line for each file in src/day_report,
  with the number of the lecture it came from. Leave __init__.py out.
- README.md has a heading, ## If the data doubled. Under it, name the file you would change first, and why.
- Everything is committed in Git, on the branch main.
