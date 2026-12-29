# Added to the filmed terminal's rc (harness reads out/rc-extra.sh).
# psql must work on every page, including pages before `source pg.env` runs, so the connection
# variables are set here from the start. PGDATABASE is deliberately NOT set: the film adds that
# line to pg.env on camera (cue 13), and psql then connects to the shop database from that point.
export PATH="$PATH:/c/Program Files/PostgreSQL/18/bin"
export PGHOST=localhost
export PGPORT=5432
export PGUSER=postgres
export PGPASSWORD=not-a-real-password
if [ -f /c/course/17/shop-db/pg.env ]; then
  set -a
  . /c/course/17/shop-db/pg.env
  set +a
fi
