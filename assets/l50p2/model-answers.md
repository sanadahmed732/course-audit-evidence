# Lecture fifty: model answers

Keep these apart from the learner files. Each is one right answer, not the only one.

The checker copies the files to a new folder and asks docker compose what it understands from compose.yaml. Then it runs the same plan under the name check-stack, with data of its own and with no open port, so it meets nothing that is running on the machine. In part one it runs load and report, and compares out/report.csv. In part two it takes the password away and looks if docker compose stops, starts the database from an empty volume, compares out/low.csv, adds one row, types down, starts again, and looks for the row. At the end it removes its containers, its volumes, its images and its folder. It never changes the learner's files, containers or volumes. What it leaves is some build cache.

These answers look right, and the checker does not accept them:

- report with PGPORT: 5433. That is the port on the machine. This is the mistake of page p17.
- report with PGHOST: localhost. In a container it is the container itself.
- report with no command. The image starts load.py.
- depends_on with - db, or with service_started. The database started, and it is not ready.
- report with the folder out in another place than /app/out.
- A password that is written in compose.yaml, also when it is the one of the course.
- stock with the volume at /var/lib/postgresql/data. It is the old place, and the image of PostgreSQL 18 stops at it. This is the mistake of page q16.
- stock with no volume with a name. The data is gone after docker compose down.
- stock with ${POSTGRES_PASSWORD} and no :? after the name. Compose goes on with an empty password.
- stock with ports, or with another image than postgres:18.7.
- stock with a database that has another name than stock.
- Work that was not committed, or a .env that is in Git.

Limits, to say plainly:

- The healthcheck asks at 127.0.0.1 for a reason. At its first start the image runs PostgreSQL for a moment with no network, to make the database and to run the init files. pg_isready with no -h says yes in that moment, and it is too early. The checker accepts an answer with no -h when it works.
- The init files run one time. A change in them does nothing to a volume that is there. A real database gets its changes from SQL files that run in order, and this is not taught here.
- POSTGRES_PASSWORD counts only at the first start. After that a new password in .env does not open the old volume, and the message is password authentication failed. The way out is ALTER ROLE in the database, or a new volume when the data can come back.
- Inside its own container the image lets psql in with no password. Page p07 uses that.
- PostgreSQL of lecture seventeen has the port 5432 on the machine. The two databases know nothing of each other, and both can have the name shop.
- A port with no 127.0.0.1 before it is open to other machines, and the firewall of Windows may not stop it.
- docker compose config prints the password. With -q it prints nothing when all is well.
- source pg.env changes the window. After it, psql in this window goes to the port 5433. A new window forgets it.
- load.py adds an order that is new, and it does not repair an order that changed. ON CONFLICT DO UPDATE would do that.
- depends_on helps at the start only. A database that stops in the middle of a job is an error in the job.
- Everything runs as the user postgres, who can do all. A company gives each job a user of its own.
- New versions of Compose have jobs with a schedule. They are experimental and off by default, and a job that starts on its schedule does not wait for its database. They are not taught here.
- trap runs docker compose down when the script ends, and the script keeps the number of the job that failed. When the window is closed in the middle, the containers can stay. docker compose down removes them.
- The checker does not see who wrote the file. It runs what is there.

# In the lecture

Everything else in these files is made by start_stack.py.

- p05, In compose.yaml, add a new line 4, four spaces in: `image: postgres:18.7`
- p05, In compose.yaml, add a new line 7, six spaces in: `POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}`
- p09, In compose.yaml, change line 18 to, six spaces in: `PGHOST: db`
- p12, In compose.yaml, change line 23 to, six spaces in: `db:`
- p12, In compose.yaml, add a new line 24, eight spaces in: `condition: service_healthy`
- p14, In compose.yaml, add a new line 5, four spaces in: `ports:`
- p14, In compose.yaml, add a new line 6, six spaces in: `- "127.0.0.1:5433:5432"`
- p17, In compose.yaml, change line 35 to, six spaces in: `PGPORT: 5432`
- q06, In compose.yaml, add a new line 12, six spaces in: `- ./init:/docker-entrypoint-initdb.d:ro`
- q09, In compose.yaml, change line 9 to, six spaces in: `POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?write it in .env}`
- q11, In load.py, change line 9 to: `TITLE = "Orders"`
- q16, In stock/compose.yaml, change line 9 to, six spaces in: `- stockdata:/var/lib/postgresql`

# Part one

This is the file at the end of the lecture. The service report is the answer. Lines 9 and 12 get this form in part two.

compose.yaml

```yaml
# The database of the shop, and the jobs that use it. docker compose reads this file.
services:
  db:
    image: postgres:18.7
    ports:
      - "127.0.0.1:5433:5432"
    environment:
      POSTGRES_DB: shop
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?write it in .env}
    volumes:
      - pgdata:/var/lib/postgresql
      - ./init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "shop"]
      interval: 2s
      retries: 30

  load:
    build: .
    environment:
      PGHOST: db
      PGDATABASE: shop
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./data:/app/data:ro

  report:
    build: .
    command: ["python", "report.py"]
    environment:
      PGHOST: db
      PGPORT: 5432
      PGDATABASE: shop
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./out:/app/out

volumes:
  pgdata:
```

# Part two

stock/compose.yaml

```yaml
# The stock of the shop, and the job that reads it.
services:
  db:
    image: postgres:18.7
    environment:
      POSTGRES_DB: stock
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?write it in .env}
    volumes:
      - stockdata:/var/lib/postgresql
      - ./init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "stock"]
      interval: 2s
      retries: 30

  low:
    build: .
    environment:
      PGHOST: db
      PGDATABASE: stock
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./out:/app/out

volumes:
  stockdata:
```