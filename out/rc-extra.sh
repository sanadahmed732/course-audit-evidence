# Added to the filmed terminal's rc (harness reads out/rc-extra.sh).
# Every page then starts with psql on PATH and the project's connection variables loaded,
# so a page that runs psql before `source pg.env` does not print "command not found".
export PATH="$PATH:/c/Program Files/PostgreSQL/18/bin"
if [ -f /c/course/17/shop-db/pg.env ]; then
  set -a
  . /c/course/17/shop-db/pg.env
  set +a
fi
