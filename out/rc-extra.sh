for d in /c/Users/runneradmin/pgsql/bin /c/pg18/pgsql/bin "/c/Program Files/PostgreSQL/18/bin"; do
  if [ -x "$d/psql.exe" ]; then export PATH="$d:$PATH"; break; fi
done
export PGHOST=localhost
export PGPORT=5432
export PGUSER=postgres
export PGPASSWORD=not-a-real-password
export PGDATABASE=shop
export PSQL_PAGER=cat
export PAGER=cat
