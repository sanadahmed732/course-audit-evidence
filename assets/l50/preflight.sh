#!/usr/bin/env bash
# preflight.sh - environment check for lecture 50. Run it BEFORE filming.
#
# Why it exists: on 29 December four films went out with psql either missing from
# PATH (lectures 23 and 24: "bash: psql: command not found") or connected to the
# wrong database (lectures 19 and 22: relation "sales.x" does not exist). The old
# gates looked for harness words only, so they passed. This checks the environment
# itself and fails loudly.
#
#   ./preflight.sh            before filming: environment, upstream database, pg.env,
#                             and every psql command in the beat sheet that relies on
#                             the default database.
#   ./preflight.sh --after    after a rehearsal: also requires this lecture's own
#                             database and its tables to exist.
#
# Exit 0 = clear to film. Exit 1 = do not film.

set -u

LECTURE="50"
HAS_PG="no"                    # no = this lecture does not touch PostgreSQL
DOCKER="yes"                    # yes = PostgreSQL runs inside docker compose for this lecture
OWN_CREATE=""            # where this lecture's own database is made
UPSTREAM_DB=""          # database that must already exist before the take
UPSTREAM_TABLES=""
OWN_SPEC=""                # db:table table|db:table ...

AFTER=0
[ "${1:-}" = "--after" ] && AFTER=1

KIT="$(cd "$(dirname "$0")" && pwd)"
fails=0
warns=0
pass() { printf '  PASS  %s\n' "$*"; }
warn() { printf '  WARN  %s\n' "$*"; warns=$((warns + 1)); }
fail() { printf '  FAIL  %s\n' "$*"; fails=$((fails + 1)); }
step() { printf '\n== %s\n' "$*"; }

printf 'preflight: lecture %s, kit %s\n' "$LECTURE" "$KIT"

# ---------------------------------------------------------------- 1. pg.env
step "1. the pg.env that gets sourced on camera"
PGENV=""
for c in "$KIT"/generated/*/pg.env "$KIT"/../17/shop-db/pg.env; do
    if [ -f "$c" ]; then PGENV="$c"; break; fi
done
PGDATABASE_VALUE=""
if [ -z "$PGENV" ]; then
    if [ "$HAS_PG" = "no" ]; then
        printf '        no pg.env in this kit, and this lecture does not use PostgreSQL\n'
    else
        warn "no pg.env found: looked in $KIT/generated/*/pg.env and $KIT/../17/shop-db/pg.env (if this lecture writes its own during filming, that is expected)"
    fi
else
    pass "pg.env: $PGENV"
    line=$(grep -E '^[[:space:]]*(export[[:space:]]+)?PGDATABASE=' "$PGENV" | tail -n 1)
    if [ -z "$line" ]; then
        printf '        PGDATABASE: not set\n'
        if [ "$LECTURE" = "17" ]; then
            printf '        (this is the delivered file: lecture 17 cue 13 teaches the learner to add the line)\n'
        elif [ "$HAS_PG" = "no" ]; then
            printf '        (this lecture does not use PostgreSQL, so the default database does not matter here)\n'
        else
            warn "PGDATABASE is not set in this copy: psql without -d connects to the database named after the user"
        fi
    else
        PGDATABASE_VALUE=$(printf '%s' "$line" | sed -e 's/^[[:space:]]*//' -e 's/^export[[:space:]]*//' -e 's/^PGDATABASE=//' -e "s/^['\"]//" -e "s/['\"][[:space:]]*$//")
        pass "PGDATABASE in this copy: $PGDATABASE_VALUE"
        if [ -n "$UPSTREAM_DB" ] && [ "$PGDATABASE_VALUE" != "$UPSTREAM_DB" ]; then
            warn "this lecture works on $UPSTREAM_DB, but a psql command without -d would go to $PGDATABASE_VALUE"
        fi
    fi
    # shellcheck disable=SC1090
    . "$PGENV"
fi

# ---------------------------------------------------------------- 2. psql
step "2. psql on PATH"
if [ "$HAS_PG" = "no" ]; then
    printf '        this lecture does not use PostgreSQL, so this is not a gate\n'
    if command -v psql >/dev/null 2>&1; then pass "psql also happens to be here: $(command -v psql)"; fi
elif command -v psql >/dev/null 2>&1; then
    pass "psql: $(command -v psql)"
    printf '        %s\n' "$(psql --version 2>&1)"
else
    fail "psql is not on PATH - the window will print 'bash: psql: command not found' (lectures 23 and 24 did)"
fi

# ---------------------------------------------------------------- 2b. docker
if [ "$DOCKER" = "yes" ]; then
    step "2b. docker, because this lecture runs PostgreSQL in a container"
    if command -v docker >/dev/null 2>&1; then
        pass "docker: $(command -v docker)"
    else
        fail "docker is not on PATH - the take would print 'bash: docker: command not found'"
    fi
    if docker compose version >/dev/null 2>&1; then
        pass "docker compose: $(docker compose version 2>&1 | head -n 1)"
    else
        fail "docker compose is not available"
    fi
    got=$(docker compose exec -T db psql -U postgres -d shop -At -c "SELECT current_database()" 2>&1)
    if [ "$got" = "shop" ]; then
        pass "container db -> current_database() = $got"
    else
        fail "container db: $(printf '%s' "$got" | head -n 1)"
    fi
fi

# ---------------------------------------------------------------- 3. databases
step "3. databases: which one psql lands in"
q() { psql -X -w -q -At -v ON_ERROR_STOP=1 -d "$1" -c "$2" 2>&1; }
check_current_db() {
    db="$1"
    got=$(q "$db" "SELECT current_database()")
    if [ "$got" = "$db" ]; then
        pass "psql -d $db -> current_database() = $got"
    else
        fail "psql -d $db -> $(printf '%s' "$got" | head -n 1)"
    fi
}
if [ "$HAS_PG" = "no" ]; then
    printf '        nothing to check\n'
else
    if [ -n "$UPSTREAM_DB" ]; then
        check_current_db "$UPSTREAM_DB"
    fi
    if [ -n "$OWN_SPEC" ]; then
        printf '%s\n' "$OWN_SPEC" | tr '|' '\n' > /tmp/preflight-spec.$$
        while IFS=: read -r db tables; do
            [ -z "$db" ] && continue
            if [ "$(q "$db" 'SELECT 1')" = "1" ]; then
                got=$(q "$db" "SELECT current_database()")
                if [ "$got" = "$db" ]; then
                    pass "psql -d $db -> current_database() = $got"
                else
                    fail "psql -d $db -> $(printf '%s' "$got" | head -n 1)"
                fi
            elif [ "$AFTER" = "1" ]; then
                fail "--after: database $db is still missing"
            elif [ -n "$OWN_CREATE" ]; then
                warn "database $db does not exist yet - it is made during filming ($OWN_CREATE)"
            else
                warn "database $db does not exist yet - it is made during filming"
            fi
        done < /tmp/preflight-spec.$$
        rm -f /tmp/preflight-spec.$$
    fi
fi

# ---------------------------------------------------------------- 4. tables
step "4. tables the lecture uses"
check_table() {
    db="$1"; tbl="$2"
    got=$(q "$db" "SELECT to_regclass('$tbl') IS NOT NULL")
    if [ "$got" = "t" ]; then
        pass "$tbl in $db"
    else
        fail "$tbl is missing from $db - the take would show 'relation \"$tbl\" does not exist'"
    fi
}
if [ "$HAS_PG" = "no" ]; then
    printf '        nothing to check\n'
else
    if [ -n "$UPSTREAM_TABLES" ]; then
        for t in $UPSTREAM_TABLES; do check_table "$UPSTREAM_DB" "$t"; done
    fi
    if [ "$AFTER" = "1" ] && [ -n "$OWN_SPEC" ]; then
        printf '%s\n' "$OWN_SPEC" | tr '|' '\n' > /tmp/preflight-spec.$$
        while IFS=: read -r db tables; do
            [ -z "$db" ] && continue
            if [ "$(q "$db" 'SELECT 1')" != "1" ]; then
                fail "--after: database $db is missing, so its tables cannot be checked"
                continue
            fi
            for t in $tables; do check_table "$db" "$t"; done
        done < /tmp/preflight-spec.$$
        rm -f /tmp/preflight-spec.$$
    elif [ -n "$OWN_SPEC" ]; then
        printf '        the tables this lecture makes are checked with --after, after a rehearsal\n'
    fi
fi

# ---------------------------------------------------------------- 5. beat sheet
step "5. psql commands in the beat sheet that do not name a database"
hits=""
seen="|"
for f in "$KIT"/run-log*.txt "$KIT"/*run-log*.txt; do
    [ -f "$f" ] || continue
    case "$seen" in *"|$f|"*) continue;; esac
    seen="$seen$f|"
    found=$(grep -nE '\$[[:space:]]+psql[[:space:]]' "$f" \
        | grep -vE -- '(^|[[:space:]])(-d|--dbname)([[:space:]]|=)' \
        | grep -viE 'CREATE[[:space:]]+DATABASE|DROP[[:space:]]+DATABASE|createdb')
    [ -n "$found" ] && hits="${hits}$(printf '%s\n' "$found" | sed "s|^|$(basename "$f"):|")"$'\n'
done
if [ -z "$hits" ]; then
    pass "none: every psql command in the beat sheet names its database (or creates one)"
else
    n=$(printf '%s' "$hits" | grep -c .)
    warn "$n psql command(s) rely on the default database:"
    printf '%s' "$hits" | while IFS= read -r h; do
        [ -n "$h" ] && printf '        %s\n' "$h"
    done
    if [ -n "$PGDATABASE_VALUE" ]; then
        printf '        default database here: %s\n' "$PGDATABASE_VALUE"
    else
        printf '        default database here: the one named after the user, because PGDATABASE is not set\n'
    fi
    if [ -n "$UPSTREAM_DB" ] && [ "$PGDATABASE_VALUE" != "$UPSTREAM_DB" ]; then
        fail "these commands need $UPSTREAM_DB but would land in ${PGDATABASE_VALUE:-the user database}: add PGDATABASE=$UPSTREAM_DB to your local pg.env, or name -d in the command"
    fi
fi

# The kits of lectures 17-25 carry no run-log, so the commands the learner is told
# to type live in TASK.md and in the header comments of the .sql files. Check those too.
step "6. psql commands in the task text and the .sql files that do not name a database"
texthits=""
for f in "$KIT"/generated/*/TASK.md "$KIT"/generated/*/*.sql; do
    [ -f "$f" ] || continue
    case "$f" in */model-answers*) continue;; esac
    found=$(grep -nE 'psql[[:space:]]+-' "$f" \
        | grep -vE -- '(^|[[:space:]])(-d|--dbname)([[:space:]]|=)' \
        | grep -viE 'CREATE[[:space:]]+DATABASE|DROP[[:space:]]+DATABASE|createdb')
    [ -n "$found" ] && texthits="${texthits}$(printf '%s\n' "$found" | sed "s|^|$(basename "$f"):|")"$'\n'
done
if [ -z "$texthits" ]; then
    pass "none: every psql command in the task text names its database"
else
    m=$(printf '%s' "$texthits" | grep -c .)
    warn "$m psql command(s) in the task text rely on the default database:"
    printf '%s' "$texthits" | while IFS= read -r h; do
        [ -n "$h" ] && printf '        %s\n' "$h"
    done
    if [ -n "$UPSTREAM_DB" ] && [ "$PGDATABASE_VALUE" != "$UPSTREAM_DB" ]; then
        fail "and these need $UPSTREAM_DB: a learner copying them lands in ${PGDATABASE_VALUE:-the user database}"
    fi
fi

# ---------------------------------------------------------------- summary
printf '\n== SUMMARY lecture %s: %d fail, %d warn\n' "$LECTURE" "$fails" "$warns"
if [ "$fails" -gt 0 ]; then
    printf 'PREFLIGHT FAILED for lecture %s - do not film.\n' "$LECTURE"
    exit 1
fi
if [ "$warns" -gt 0 ]; then
    printf 'PREFLIGHT PASSED WITH WARNINGS for lecture %s - read them before you film.\n' "$LECTURE"
    exit 0
fi
printf 'PREFLIGHT PASSED for lecture %s.\n' "$LECTURE"
exit 0
