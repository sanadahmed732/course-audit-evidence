#!/bin/bash
# prestage-p1.sh - the state the lecture 23 part one shot opens on, built off camera.
# The folders of lectures 17 to 21, the tables they leave in the database shop, and the two
# files of lecture 23. There is no folder 23 on purpose: cue 3 films mkdir 23.
#
# Run 52498998383 died inside the take because big.sql starts with TRUNCATE and clean.sql ends
# with VACUUM: the role shop had only SELECT/INSERT/UPDATE/DELETE, and sales.payments had never
# been made (the seed only makes customers and orders). So the tables are made and handed to
# shop here, and big.sql is run once off camera to prove the film's own run will work.
set -u
REPO='/d/a/course-audit-evidence/course-audit-evidence'
A="$REPO/assets"
echo "PRESTAGE-P1 start"
bash "$A/l21/pg-setup.sh" || exit 1
mkdir -p /c/course/17/shop-db /c/course/18 /c/course/19 /c/course/20 /c/course/21 || exit 1
cp "$A/l21/pg.env" /c/course/17/shop-db/pg.env || exit 1
cp "$A/l18/start_queries.py" /c/course/18/ || exit 1
cp "$A/l19/start_joins.py" /c/course/19/ || exit 1
cp "$A/l20/start_totals.py" /c/course/20/ || exit 1
cp "$A/l21/start_rows.py" /c/course/21/ || exit 1
for d in 18 19 20 21; do
  cd "/c/course/$d" || exit 1
  s=$(ls start_*.py | head -1)
  python "$s" || exit 1
done
cp "$A/l23/start_fast.py" "$A/l23/check_fast.py" "$A/l23/camera_fast.py" /c/course/ || exit 1
for f in /c/course/18/shop-queries/fill.sql /c/course/19/shop-joins/payments.sql \
         /c/course/20/shop-totals/lines.sql /c/course/21/shop-rows/feed.sql \
         /c/course/17/shop-db/pg.env /c/course/start_fast.py /c/course/check_fast.py /c/course/camera_fast.py; do
  [ -f "$f" ] || { echo "PRESTAGE-P1 MISSING $f"; exit 1; }
done
[ -d /c/course/23 ] && { echo "PRESTAGE-P1 23-EXISTS"; exit 1; }

# pg-setup.sh exports PATH only inside itself, so the filmed window had no psql at all
# (run 52508567896 filmed `bash: psql: command not found` in every cue that used it). These two
# files are for the harness console; the filmed shell gets out/rc-extra.sh instead.
for rc in /c/Users/runneradmin/.bashrc /c/Users/runneradmin/.bash_profile; do
  touch "$rc"
  grep -q 'pgsql/bin' "$rc" || echo 'export PATH="/c/Users/runneradmin/pgsql/bin:$PATH"' >> "$rc"
done
export PATH="/c/Users/runneradmin/pgsql/bin:$PATH"
# The filmed shell is `bash.exe --rcfile /c/course/.rc -i`, so ~/.bashrc is never read: the
# harness appends out/rc-extra.sh to that .rc. Prove it the way the harness does, in a clean
# environment (run 52523940157 filmed `bash: psql: command not found` because the first check
# inherited the PATH this script had just exported).
printf 'export PATH="/c/Users/runneradmin/pgsql/bin:$PATH"\n' > /tmp/rc-proof
if ! env -i PATH=/usr/bin:/bin HOME=/c/Users/runneradmin bash --rcfile /tmp/rc-proof -i -c 'command -v psql' >/dev/null 2>&1; then
  echo "PRESTAGE-P1 PSQL-NOT-ON-FILMED-PATH"; exit 1
fi
echo "PRESTAGE-P1 filmed-psql-ok"
. /c/course/17/shop-db/pg.env || exit 1
cd /c/course || exit 1
# every table the seed made goes to the role the film connects as: the kit's files DROP and
# TRUNCATE and VACUUM, and each of those needs ownership (run 52503838510: must be owner of
# table lines, after payments had already been made).
for t in $(PGPASSWORD=not-a-real-password psql -h 127.0.0.1 -U postgres -d shop -tAc \
             "SELECT tablename FROM pg_tables WHERE schemaname = 'sales'"); do
  t=$(echo "$t" | tr -d '[:space:]')
  [ -z "$t" ] && continue
  PGPASSWORD=not-a-real-password psql -h 127.0.0.1 -U postgres -d shop -q \
    -c "ALTER TABLE sales.\"$t\" OWNER TO shop" || { echo "PRESTAGE-P1 owner-failed $t"; exit 1; }
  echo "PRESTAGE-P1 owner=$t"
done
# the three tables the seed does not make, made by the role that will use them
psql -v ON_ERROR_STOP=1 -q -f /c/course/19/shop-joins/payments.sql || { echo "PRESTAGE-P1 payments-failed"; exit 1; }
psql -v ON_ERROR_STOP=1 -q -f /c/course/20/shop-totals/lines.sql || { echo "PRESTAGE-P1 lines-failed"; exit 1; }
psql -v ON_ERROR_STOP=1 -q -f /c/course/21/shop-rows/feed.sql || { echo "PRESTAGE-P1 feed-failed"; exit 1; }
# the shop that the film opens on: big, and made by the film's own file, once, off camera.
# start_fast.py writes the project beside itself, so it is run from 23, as cue 3 films it.
mkdir -p /c/course/23 || exit 1
cp /c/course/start_fast.py /c/course/check_fast.py /c/course/23/ || exit 1
cd /c/course/23 && python start_fast.py || exit 1
cd /c/course/23/shop-fast || exit 1
psql -q -f big.sql || { echo "PRESTAGE-P1 big-failed"; exit 1; }
c=$(psql -tAc "SELECT count(*) FROM sales.orders" | tr -d '[:space:]')
p=$(psql -tAc "SELECT count(*) FROM sales.payments" | tr -d '[:space:]')
echo "PRESTAGE-P1 rows orders=$c payments=$p"
[ "$c" = "500000" ] || { echo "PRESTAGE-P1 NOT-BIG"; exit 1; }
[ "$p" -gt 1000 ] || { echo "PRESTAGE-P1 NO-PAYMENTS"; exit 1; }
# back to the small shop: cue 3 films big.sql itself
psql -q -f back.sql || { echo "PRESTAGE-P1 back-failed"; exit 1; }
cd /c/course && rm -rf /c/course/23 || { echo "PRESTAGE-P1 rm23-failed"; exit 1; }
[ -d /c/course/23 ] && { echo "PRESTAGE-P1 23-EXISTS"; exit 1; }
git config --global user.name "Ahmed Sanad" || exit 1
git config --global user.email "sanadahmed732@users.noreply.github.com" || exit 1
git config --global init.defaultBranch main || exit 1
echo "PRESTAGE-P1 done folders=$(ls -1 /c/course | tr '\n' ' ')"
