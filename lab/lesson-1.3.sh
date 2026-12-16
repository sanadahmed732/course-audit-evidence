#!/usr/bin/env bash
# lesson-1.3-gitbash.sh -- runner sequence for Lesson 1.3 (Unit 02, second half).
# Data is synthetic and marked as such. No real personal data, no secrets.
# Every step prints its command, its real output, and its exit code.
# Run: bash lab/lesson-1.3.sh   (from the repository root)

set +e
set +o pipefail

R="$GITHUB_WORKSPACE/data-engineering-course"
D="$HOME/Downloads"

echo "=== ENV"
bash --version | head -n 1
uname -s -r -m
git --version
echo "BASH_PATH: $(command -v bash)"
echo "PWD0: $(pwd)"
echo "HOME0: $HOME"
echo "SHELLOPTS0: $SHELLOPTS"
echo "PIPEFAIL0: $(set -o | grep -E '^pipefail')"
echo "RUNNER_OS: ${RUNNER_OS:-n/a}"
echo "GITHUB_RUN_ID: ${GITHUB_RUN_ID:-n/a}"

echo ""
echo "=== SETUP (a fresh runner has no memory of Lesson 1.2, so its end state is rebuilt here)"
mkdir -p "$R" "$D"
mkdir -p "$R/00-notes" "$R/01-foundations" "$R/02-python" "$R/03-sql" "$R/04-projects" "$R/99-scratch"
mkdir -p "$R/data/2026/12"
printf 'course project\n' > "$R/README.md"
cat > "$R/data/2026/12/pipeline.log" <<'EOF_LOG1'
2026-12-15 22:00:01 INFO  job=nightly_orders start (synthetic log)
2026-12-15 22:00:04 INFO  read 2 rows
2026-12-15 22:01:11 ERROR upload failed: timeout after 30s order=ORD-9911
2026-12-15 22:03:44 WARN  retry 1/3
2026-12-15 22:04:02 ERROR upload failed: timeout after 30s order=ORD-9912
2026-12-15 22:04:30 INFO  job=nightly_orders end
EOF_LOG1
cat > "$R/data/2026/12/orders_2026-12-15.csv" <<'EOF_ORD1'
synthetic,order_id,amount
2026-12-15T22:01:11Z,ORD-9911,120.50
2026-12-15T22:03:44Z,ORD-9912,80.00
EOF_ORD1
cat > "$D/orders_2026-12-15.csv" <<'EOF_ORD2'
synthetic,order_id,amount
2026-12-15T22:01:11Z,ORD-9911,120.50
2026-12-15T22:03:44Z,ORD-9912,80.00
EOF_ORD2
cat > "$D/pipeline_2026-12-16.log" <<'EOF_LOG2'
2026-12-16 22:00:02 INFO  job=nightly_orders start (synthetic log)
2026-12-16 22:00:05 INFO  read 3 rows
2026-12-16 22:02:20 WARN  retry 1/3
2026-12-16 22:02:41 ERROR upload failed: timeout after 30s order=ORD-9921
2026-12-16 22:03:10 ERROR upload failed: connection reset order=ORD-9922
2026-12-16 22:03:55 INFO  job=nightly_orders end
EOF_LOG2
cd "$R" || exit 1
echo "SETUP_DONE pwd=$(pwd)"

step() {
  local name="$1" line="$2"
  echo ""
  echo "=== $name"
  echo "### CMD: $line"
  eval "$line"
  local rc=$?
  echo "### STEP $name EXIT=$rc"
}

step S01 'bash --version | head -n 1; uname -s -r -m; git --version; pwd; echo "HOME=$HOME"'
step S02 'cd data/2026/12 && pwd'
step S03 'grep ERROR pipeline.log'
step S04 'grep ERROR nope.log; echo "DOLLARQ=$?"'
step S05 'grep FATAL pipeline.log; echo "DOLLARQ=$?"'
step S06 'grep ERROR pipeline.log | wc -l'
step S07 'cut -d" " -f3 pipeline.log | sort | uniq -c'
step S08 'grep -c ERROR pipeline.log; grep ERROR pipeline.log | wc -l'
step S09 'grep ERROR pipeline.log > errors.txt; cat errors.txt; wc -l errors.txt'
step S10 'grep WARN pipeline.log >> errors.txt; wc -l errors.txt'
step S11 'grep WARN pipeline.log > errors.txt; wc -l errors.txt; cat errors.txt'
step S12 'cat pipeline.log nope.log > both.txt 2> err.txt; wc -l both.txt; cat err.txt'
step S13 'cat pipeline.log nope.log > both2.txt 2>&1; grep -c "No such file" both2.txt'
step S14 'cat pipeline.log nope.log 2>&1 > order.txt; wc -l order.txt'
step S15 'grep -q ERROR pipeline.log; echo "DOLLARQ=$?"'
step S16 'grep -q FATAL pipeline.log; echo "DOLLARQ=$?"'
step S17 'ls nope; echo "DOLLARQ=$?"'
step S18 'MYLOG=pipeline.log; echo "MYLOG=$MYLOG"'
step S19 'bash -c '\''echo CHILD=[$MYLOG]'\'''
step S20 'export MYLOG; bash -c '\''echo CHILD=[$MYLOG]'\'''
step S21 'echo "$PATH" | cut -d: -f1,2,3; nope; echo "DOLLARQ=$?"'
step S22 'echo "HOME=$HOME"; ls "$HOME/Downloads"'
step S23 'cp "$HOME/Downloads/pipeline_2026-12-16.log" .; ls *.log'
step S24 'wc -l *.log'
step S25 'cat *.log | grep ERROR | wc -l'
step S26 'grep -c ERROR *.log'
step S27 'cat *.dat; echo "DOLLARQ=$?"'
step S28 'set +o pipefail; grep -q FATAL *.log | wc -l; echo "DOLLARQ=$?"'
step S29 'set -o pipefail; grep -q FATAL *.log | wc -l; echo "DOLLARQ=$?"'
step S30 'wc -l pipeline.log; wc --lines pipeline.log; set +o pipefail'
step S31 'wc -z pipeline.log; echo "DOLLARQ=$?"'
step S32 'grep ERROR pipeline.log > .; echo "DOLLARQ=$?"'

echo ""
echo "=== DONE"
ls -l
