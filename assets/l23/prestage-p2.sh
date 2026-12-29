#!/bin/bash
# prestage-p2.sh - what part one leaves behind, rebuilt off camera for part two.
# shop-fast with the five queries, the big shop, part one's answers (one.sql, add.sql,
# indexes.sql, the two measured times in claims.csv) and the commit of part one.
set -u
REPO='/d/a/course-audit-evidence/course-audit-evidence'
A="$REPO/assets"
echo "PRESTAGE-P2 start"
bash "$A/l23/prestage-p1.sh" || exit 1
export PATH="/c/Users/runneradmin/pgsql/bin:$PATH"
mkdir -p /c/course/23 || exit 1
cp /c/course/start_fast.py /c/course/check_fast.py /c/course/23/ || exit 1
cd /c/course/23 && python start_fast.py || exit 1
cd /c/course/23/shop-fast || exit 1
. /c/course/17/shop-db/pg.env || exit 1
psql -f big.sql || exit 1
cp /c/course/camera_fast.py /c/course/23/camera_fast.py || exit 1
cd /c/course/23 || exit 1
python camera_fast.py 1 || exit 1
cd /c/course/23/shop-fast || exit 1
# the two numbers part one typed on camera, taken from the same two files here
b=$(grep 'Execution Time' before/order.txt | grep -o '[0-9][0-9.]*')
a=$(grep 'Execution Time' after/order.txt | grep -o '[0-9][0-9.]*')
[ -n "$b" ] && [ -n "$a" ] || { echo "PRESTAGE-P2 NO-TIMES"; exit 1; }
sed -i "2s/.*/order,2,$b,$a/" claims.csv || exit 1
sed -n 2p claims.csv
cat > one.sql <<'SQL'
EXPLAIN ANALYZE
SELECT order_id, ordered_on, amount
FROM sales.orders
WHERE customer_id = 4242;
SQL
cat > add.sql <<'SQL'
\timing on
BEGIN;
INSERT INTO sales.lines (line_id, order_id, product, region, amount)
SELECT 2000000 + n, n * 5, 'Tea', 'Cairo', n FROM generate_series(1, 100000) AS n;
ROLLBACK;
SQL
git init -q -b main || exit 1
git add . || exit 1
git commit -q -m "Answer part one" || exit 1
psql -f clean.sql || exit 1
echo "PRESTAGE-P2 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD)"
