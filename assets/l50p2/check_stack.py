# Checks the two jobs of lecture fifty. Run it from inside shop-stack, with Docker Desktop running:
#   python ../check_stack.py 1
#   python ../check_stack.py 2
# It copies your files to a new folder, runs your compose.yaml there under the name check-stack, with data of its own, and removes what it made.
# It never changes your files, your containers or your volumes, and it opens no port. It needs no library. Screen output is ASCII only.
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

NAME = "check-stack"
IMAGES = ("postgres:18.7", "python:3.14.11-slim")
not_ready = []
volumes = set()


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        line = str(line).replace(str(root), "(copy)").replace(root.as_posix(), "(copy)")
        print("         " + line.encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def run(*words, cwd=None):
    """Run a program. POSTGRES_PASSWORD of this window is taken away, so that only .env counts."""
    clean = {name: value for name, value in os.environ.items() if name.upper() not in ("POSTGRES_PASSWORD", "COMPOSE_FILE", "COMPOSE_PROJECT_NAME", "COMPOSE_PROFILES")}
    done = subprocess.run([str(word) for word in words], cwd=cwd, env=clean, capture_output=True, encoding="utf-8", errors="replace")
    return done.returncode, done.stdout, done.stderr


def compose(place, *words):
    return run("docker", "compose", "-p", NAME, "--progress", "quiet", "-f", "check.json", *words, cwd=place)


def last(text):
    lines = [line.strip() for line in text.splitlines() if line.strip() and "level=warning" not in line]
    errors = [line for line in lines if re.match(r"[\w.]*[Ee]rror[\w.]*: ", line)]
    return (errors or lines or ["(it said nothing)"])[-1]


def read(place):
    """What docker compose understands from compose.yaml. It gives back the services, and what is wrong."""
    path = place / "compose.yaml"
    if not path.is_file():
        return None, ["There is no such file"]
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        found = re.match(r"\s*-?\s*[\"']?\w*PASSWORD[\"']?\s*[:=]\s*[\"']?([^\"'\s#]+)", line)
        if found and not found[1].startswith("$"):
            return None, [f"A password is written in line {number}. This file goes to Git", "Expected : ${POSTGRES_PASSWORD}, and the password in .env"]
    code, out, said = run("docker", "compose", "-p", NAME, "config", "--format", "json", cwd=place)
    if code:
        return None, ["docker compose does not understand it :", last(said)]
    return json.loads(out), []


def waits(services, name):
    link = (services[name].get("depends_on") or {}).get("db") or {}
    if link.get("condition") == "service_healthy":
        return []
    return [f"{name} does not wait until db is healthy", "Expected : depends_on, db, condition: service_healthy", f"Yours    : {link.get('condition', 'no depends_on for db')}"]


def write(place, plan):
    """The same plan with no open port and no fixed name, so it meets nothing that is running on this machine."""
    for service in plan["services"].values():
        service.pop("ports", None)
        service.pop("container_name", None)
    for kind in ("volumes", "networks"):
        for one in (plan.get(kind) or {}).values():
            one.pop("name", None)
    plan.pop("name", None)
    (place / "check.json").write_text(json.dumps(plan), encoding="utf-8")


def job(place, name):
    """Run one job. It gives back what is wrong, with the reason of the database when there is one."""
    code, out, said = compose(place, "run", "--rm", "-T", name)
    if not code:
        return []
    logs = compose(place, "logs", "--no-log-prefix", "db")
    logs = logs[1] + logs[2]
    if "/var/lib/postgresql/data (unused mount/volume)" in logs:
        return ["db stopped before it started. Its log says :", "/var/lib/postgresql/data (unused mount/volume)", "From PostgreSQL 18 on, the volume goes to /var/lib/postgresql"]
    if "exited" in said and "dependency failed" in said:
        errors = [line.strip() for line in logs.splitlines() if re.search(r"error|fatal", line, re.I)]
        return ["db stopped before it started. Its log says :", (errors or [last(logs)])[0]]
    problems = [f"docker compose run --rm {name} ended with {code}"]
    lines = [line for line in out.splitlines() if line.startswith(("STOPPED", "Reason"))]
    problems += lines or [last(said or out)]
    port = re.search(r"port (\d+)\.", out)
    if name == "report" and "/app/load.py" in said + out:
        problems.append("That is load.py. The command of report is python report.py")
    elif port and port[1] != "5432":
        problems.append(f"Between the containers the port is 5432. {port[1]} is a door on your machine only")
    elif "at localhost" in out or "at 127.0.0.1" in out:
        problems.append("In a container, localhost is the container itself. The database has the name db")
    elif "Connection refused" in out:
        problems.append("Was db healthy too early? pg_isready needs -h 127.0.0.1")
    return problems


def result(place, name, want):
    path = place / "out" / name
    if not path.is_file():
        return [f"The job ended well, and there is no out/{name} on this machine", "Expected : the folder out is /app/out in the container"]
    got = path.read_text(encoding="utf-8", errors="replace")
    return [] if got == want else [f"out/{name} is not the answer for the data of the checker", f"Expected : {want.splitlines()}", f"Yours    : {got.splitlines()[:6]}"]


def report(place):
    plan, problems = read(place)
    if problems:
        return problems
    services = plan["services"]
    missing = [name for name in ("db", "load", "report") if name not in services]
    if missing:
        return [f"There is no service with the name {missing[0]}"]
    problems = waits(services, "report")
    if problems:
        return problems
    (place / "data" / "orders.csv").write_text("order_id,day,product,amount\n1,2027-01-05,Dates,30.00\n2,2027-01-05,Figs,41.50\n3,2027-01-06,Dates,60.00\n", encoding="ascii")
    write(place, plan)
    return job(place, "load") or job(place, "report") or result(place, "report.csv", "product,orders,money\nDates,2,90.00\nFigs,1,41.50\n")


def stock(place):
    (place / ".env").unlink(missing_ok=True)
    if (place / "compose.yaml").is_file():
        code, _, said = run("docker", "compose", "-p", NAME, "config", "-q", cwd=place)
        if not code:
            return ["There was no password in .env, and docker compose went on", "Expected : it stops. ${NAME:?a few words} does that"]
    (place / ".env").write_text("POSTGRES_PASSWORD=not-a-real-password\n", encoding="ascii")
    plan, problems = read(place)
    if problems:
        return problems
    services = plan["services"]
    missing = [name for name in ("db", "low") if name not in services]
    if missing:
        return [f"There is no service with the name {missing[0]}"]
    if services["db"].get("image") != IMAGES[0]:
        return ["The image of db", f"Expected : {IMAGES[0]}", f"Yours    : {services['db'].get('image', 'no image')}"]
    if services["db"].get("ports"):
        return ["db has an open port on this machine, and nobody asked for it"]
    problems = waits(services, "low")
    if problems:
        return problems
    (place / "init" / "stock.sql").write_text("CREATE TABLE stock (product text PRIMARY KEY, quantity integer NOT NULL);\nINSERT INTO stock VALUES ('Dates', 3), ('Figs', 90);\n", encoding="ascii")
    write(place, plan)
    problems = job(place, "low") or result(place, "low.csv", "product,quantity\nDates,3\n")
    if problems:
        return problems
    code, _, said = compose(place, "exec", "-T", "db", "psql", "-U", "postgres", "-d", "stock", "-c", "INSERT INTO stock VALUES ('Mint', 1)")
    if code:
        return ["The database stock did not take a new row", last(said)]
    box = compose(place, "ps", "-aq", "db")[1].split()
    if box:
        volumes.update(run("docker", "inspect", "-f", '{{range .Mounts}}{{if eq .Type "volume"}}{{.Name}} {{end}}{{end}}', *box)[1].split())
    compose(place, "down")
    problems = job(place, "low")
    if problems:
        return problems
    if "Mint,1" not in (place / "out" / "low.csv").read_text(encoding="utf-8", errors="replace"):
        return ["A new row was gone after docker compose down", "Expected : the data of db is in a volume with a name"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    names = [one[3:].strip('"') for one in run("git", "status", "--porcelain", "--untracked-files=all")[1].splitlines()]
    if names:
        return ["Not committed : " + ", ".join(names[:6])]
    secret = [name for name in run("git", "ls-files")[1].split() if name.endswith(".env")]
    return [f"{secret[0]} is in Git. A password never goes there"] if secret else []


reader = argparse.ArgumentParser(prog="check_stack.py", description="Check the two jobs of lecture fifty")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("report.py").exists():
    print("NOT READY: this is not shop-stack. Check pwd.")
    sys.exit(1)
if not shutil.which("docker") or run("docker", "info")[0]:
    print("NOT READY: Docker does not answer. Start Docker Desktop, wait until it says that it is running, then ask again.")
    sys.exit(1)
for image in IMAGES:
    if run("docker", "image", "inspect", image)[0]:
        print(f"NOT READY: an image is not here. Type docker pull {image}")
        sys.exit(1)

root = Path(tempfile.mkdtemp(prefix="check_stack_"))
place = root / "copy"
try:
    if part == 1:
        shutil.copytree(".", place, ignore=shutil.ignore_patterns(".git", "out", "stock", "later", "*.env"))
        (place / ".env").write_text("POSTGRES_PASSWORD=not-a-real-password\n", encoding="ascii")
    else:
        shutil.copytree("stock", place, ignore=shutil.ignore_patterns("out"))
    (place / "out").mkdir()
    if part == 1:
        show("compose.yaml", report(place))
    else:
        show("stock/compose.yaml", stock(place))
finally:
    if (place / "check.json").is_file():
        compose(place, "down", "-v", "--rmi", "local", "--remove-orphans")
    for volume in volumes:
        run("docker", "volume", "rm", volume)
    shutil.rmtree(root, ignore_errors=True)
show("Git", saved())
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
