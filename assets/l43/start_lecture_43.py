"""Lecture 43 start script. Run it ONCE, OFF CAMERA, before page p01.

    python start_lecture_43.py

Run it in /c/de-course. Creates the source tree of the lecture in the folder
lecture-43: code only, no data files. Both parts of the lecture work in this
one folder, so it is never run again between them.

Standard library only: nothing to install. Tested with Python 3.14.10.

The worker and consumer processes are real, on this computer. The cluster and
the broker are a LOCAL SIMULATION. Apache Spark, Apache Kafka, Apache Flink, a
real broker and a real cluster are NOT TESTED here.

It refuses to touch an existing folder. --reset deletes the whole folder and
starts again from page p01. ASCII output only.
"""
import argparse
import platform
import shutil
import sys
from pathlib import Path

FOLDER = "lecture-43"
TESTED = "3.14.10"
FILES = {}

FILES['workers.py'] = r'''"""Part one: six small decisions behind every distributed job."""
import zlib


def split(rows, parts):
    """Cut the rows into equal chunks, one for every worker."""
    chunks = None
    # deal the rows like cards
    return chunks


def add_order(partial, row):
    """Add one order to {city: (cents, orders)}. Runs inside a worker."""
    # keep the sum and the count, never an average


def merge(final, partial):
    """Add the small result of one worker to the final result."""
    for city, (cents, orders) in partial.items():
        previous = final.get(city, (0, 0))
        # add sum to sum, and count to count


def partition_of(key, parts):
    """Return the partition of a key: the same answer in every process."""
    number = None
    # a hash that does not change between processes
    return number


def salt_key(key, n, heavy, spread):
    """Break a heavy key into a few smaller ones. Others stay as they are."""
    salted = None
    # row number n decides which piece it goes to
    return salted


def lost_tasks(tasks, done):
    """Return the tasks whose result never arrived."""
    lost = None
    # only these run again
    return lost
'''

FILES['stream.py'] = r'''"""Part two: six small decisions behind every stream."""


def poll(log, offset, limit):
    """Return the next events after our place in the log."""
    batch = None
    # start at our offset, and take only a few
    return batch


def handle(batch, offset, process, commit):
    """Process a batch and remember our new place, in the safe order."""
    # do the work first, then move the bookmark


def fresh_only(batch, seen):
    """Return the events that this group did not count before."""
    fresh = None
    # the event id decides, not its place in the log
    return fresh


def window_start(minute, size):
    """Return the first minute of the window that holds this minute."""
    start = None
    # cut time into equal pieces
    return start


def closed_windows(windows, newest, allowed, size):
    """Return the windows that we stop waiting for."""
    closed = None
    # wait a little behind the newest event we saw
    return closed


def assign(partitions, members, index):
    """Return the partitions of one member of the group."""
    mine = None
    # every partition has exactly one reader in a group
    return mine
'''

FILES['shop.py'] = r'''"""Synthetic orders and shared helpers. Standard library only."""
import json
import os
import random
from pathlib import Path

DATA = Path("data") / "orders.jsonl"
WORK = Path("work")
CITIES = ["Cairo", "Alexandria", "Tanta", "Zifta",
          "Mansoura", "Aswan", "Luxor", "Suez"]
PRICES = [4550, 12000, 8975, 1525, 23000, 6499]  # cents


class NotBuilt(Exception):
    """A function of the lesson still has no answer in it."""


def make_orders(count=20_000):
    """Seven orders of ten come from Cairo. That is the skew of the lesson."""
    pick = random.Random(43).random
    return [{"order_id": f"O-{n:05}",
             "city": "Cairo" if pick() < 0.7 else CITIES[1 + int(pick() * 7)],
             "cents": PRICES[int(pick() * 6)]} for n in range(1, count + 1)]


def read_orders():
    lines = DATA.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def save(path, value):
    """Write beside the file, then swap. A dead worker leaves no half file."""
    path.parent.mkdir(exist_ok=True)
    temporary = path.with_suffix(f".{os.getpid()}.tmp")
    temporary.write_text(json.dumps(value), encoding="utf-8")
    temporary.replace(path)


def money(cents):
    return f"{cents / 100:.2f}"


def built(value, name):
    if value is None:
        raise NotBuilt(f"{name}: not built yet")
    return value


def run(main):
    """Run a script, and turn NotBuilt into one short line."""
    try:
        return main() or 0
    except NotBuilt as error:
        print(error)
        return 1
'''

FILES['make_orders.py'] = r'''"""Write the synthetic orders of part one: python make_orders.py"""
import json

import shop


def main():
    orders = shop.make_orders()
    shop.DATA.parent.mkdir(exist_ok=True)
    shop.DATA.write_text("".join(json.dumps(order) + "\n" for order in orders),
                         encoding="utf-8", newline="\n")
    print(f"Wrote {shop.DATA.as_posix()}: {len(orders)} synthetic orders")


if __name__ == "__main__":
    main()
'''

FILES['map_worker.py'] = r'''"""One worker process. job.py starts it: python map_worker.py CHUNK [--die]"""
import json
import os
import sys

import shop
import workers


def main():
    number = sys.argv[1]
    rows = json.loads(
        (shop.WORK / f"chunk-{number}.json").read_text(encoding="utf-8"))
    partial = {}
    for at, row in enumerate(rows):
        workers.add_order(partial, row)
        if "--die" in sys.argv and at == len(rows) // 2:
            os._exit(1)  # practice: the machine is gone, no goodbye
    shop.save(shop.WORK / f"map-{number}.json", partial)


if __name__ == "__main__":
    main()
'''

FILES['job.py'] = r'''"""Sales by city with several worker processes on THIS computer.

    python job.py --workers 4
    python job.py --workers 4 --kill 2    (practice: worker 2 dies halfway)

The processes are real. The cluster is not: this is a LOCAL SIMULATION.
"""
import argparse
import json
import shutil
import subprocess
import sys

import shop
import workers


def start(tasks, kill=None):
    """Start one process for every task, and wait for all of them."""
    running = {task: subprocess.Popen(
        [sys.executable, "map_worker.py", str(task)]
        + (["--die"] if task == kill else [])) for task in tasks}
    for task, process in running.items():
        if process.wait() != 0:
            print(f"Worker {task}   : died, exit code {process.returncode}")


def results(tasks):
    """Return {task: partial result} for the tasks that finished."""
    paths = {task: shop.WORK / f"map-{task}.json" for task in tasks}
    return {task: json.loads(path.read_text(encoding="utf-8"))
            for task, path in paths.items() if path.exists()}


def main():
    parser = argparse.ArgumentParser(description="A small distributed job")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--kill", type=int)
    options = parser.parse_args()
    rows = shop.read_orders()
    chunks = shop.built(workers.split(rows, options.workers), "Split      ")
    print(f"Split      : {' '.join(str(len(chunk)) for chunk in chunks)}")
    shutil.rmtree(shop.WORK, ignore_errors=True)
    tasks = list(range(options.workers))
    for task in tasks:
        shop.save(shop.WORK / f"chunk-{task}.json", chunks[task])
    start(tasks, options.kill)
    done = results(tasks)
    if done and not any(done.values()):
        raise shop.NotBuilt("Map        : not built yet")
    print(f"Map        : {len(done)} of {len(tasks)} workers finished")
    if len(done) < len(tasks):
        lost = shop.built(workers.lost_tasks(tasks, done), "Lost tasks ")
        print(f"Run again  : task {', '.join(map(str, lost))}")
        start(lost)
        done = results(tasks)
        print(f"Map        : {len(done)} of {len(tasks)} workers finished")
    final = {}
    for partial in done.values():
        workers.merge(final, partial)
    if not final:
        raise shop.NotBuilt("Reduce     : not built yet")
    for city, (cents, orders) in sorted(final.items()):
        print(f"  {city:10} {orders:>6} orders, "
              f"average {shop.money(cents / orders):>7}")
    alone = {}
    for row in rows:
        cents, orders = alone.get(row["city"], (0, 0))
        alone[row["city"]] = (cents + row["cents"], orders + 1)
    same = alone == {city: tuple(value) for city, value in final.items()}
    print(f"Same as one process: {'yes' if same else 'NO'}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['compare.py'] = r'''"""One process against four: python compare.py

The seconds depend on your computer. Small data often loses: starting the
processes and moving the rows can cost more than the work itself.
"""
import os
import subprocess
import sys
import time


def main():
    print(f"Processors on this computer: {os.cpu_count()}")
    for count in (1, 4):
        begin = time.perf_counter()
        subprocess.run([sys.executable, "job.py", "--workers", str(count)],
                       stdout=subprocess.DEVNULL, check=True)
        print(f"{count} worker(s): {time.perf_counter() - begin:.2f} seconds")


if __name__ == "__main__":
    main()
'''

FILES['hash_test.py'] = r'''"""Do two processes agree on a hash? python hash_test.py"""
import os
import subprocess
import sys

import shop
import workers


def ask(code):
    """Run the same line in two new processes, and compare the answers."""
    env = {key: value for key, value in os.environ.items()
           if key != "PYTHONHASHSEED"}
    answers = [subprocess.run([sys.executable, "-c", code], env=env,
                              capture_output=True, text=True).stdout
               for _ in range(2)]
    return "the same" if answers[0] == answers[1] else "DIFFERENT"


def main():
    print("hash('Cairo') in two processes       : "
          + ask("print(hash('Cairo'))"))
    shop.built(workers.partition_of("Cairo", 4), "partition_of")
    print("partition_of('Cairo') in two processes: "
          + ask("import workers; print(workers.partition_of('Cairo', 4))"))
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['shuffle.py'] = r'''"""Which reducer gets which rows?

    python shuffle.py           python shuffle.py --salt

This one only counts, in a single process: a LOCAL SIMULATION of a shuffle.
"""
import sys
from collections import Counter

import shop
import workers

REDUCERS, SPREAD = 4, 8


def main():
    rows = shop.read_orders()
    salted = "--salt" in sys.argv
    sizes, pieces = Counter(), set()
    for n, row in enumerate(rows):
        key = row["city"]
        if salted:
            key = shop.built(workers.salt_key(key, n, {"Cairo"}, SPREAD),
                             "Salt")
        sizes[shop.built(workers.partition_of(key, REDUCERS),
                         "Partition")] += 1
        pieces.add(key)
    for number in range(REDUCERS):
        print(f"Reducer {number}: {sizes[number]:>6} rows "
              f"{'#' * (sizes[number] // 500)}")
    print(f"Keys     : {len(pieces)}")
    print(f"Busiest  : {max(sizes.values()) / len(rows):.0%} of all rows")
    if salted:
        print("One more small step must join the pieces of Cairo again")
    else:
        cities = len({row['city'] for row in rows})
        print(f"Move rows as they are      : {len(rows)}")
        print(f"Move small results instead : at most {4 * cities}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['log_sim.py'] = r'''"""A LOCAL SIMULATION of a partitioned event log. It is not Kafka.

One text file per partition in sim_topic, and one small SQLite file for the
offsets of every group. No broker, no network, no replication.
"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import shop
import workers

TOPIC = Path("sim_topic")
PARTITIONS = 4
OFFSETS = TOPIC / "offsets.db"


def path(partition):
    return TOPIC / f"orders-{partition}.jsonl"


def append(events):
    """Add events at the end. The key decides the partition."""
    TOPIC.mkdir(exist_ok=True)
    for event in events:
        partition = shop.built(
            workers.partition_of(event["customer"], PARTITIONS), "Partition")
        with open(path(partition), "a", encoding="utf-8",
                  newline="\n") as log:
            log.write(json.dumps(event) + "\n")


def read(partition):
    """All events of one partition. The line number is the offset."""
    if not path(partition).exists():
        return []
    return [json.loads(line) for line in
            path(partition).read_text(encoding="utf-8").splitlines()]


def everything():
    """All events in the order in which they arrived."""
    return sorted((event for partition in range(PARTITIONS)
                   for event in read(partition)),
                  key=lambda event: event["arrived_as"])


def connect():
    TOPIC.mkdir(exist_ok=True)
    db = sqlite3.connect(OFFSETS, timeout=30)
    db.execute("CREATE TABLE IF NOT EXISTS offsets (team TEXT, part INTEGER, "
               "next INTEGER, PRIMARY KEY (team, part))")
    return db


def committed(group, partition):
    with closing(connect()) as db:
        row = db.execute("SELECT next FROM offsets WHERE team = ? AND part = ?",
                         (group, partition)).fetchone()
    return row[0] if row else 0


def commit(group, partition, offset):
    with closing(connect()) as db, db:
        db.execute("INSERT OR REPLACE INTO offsets VALUES (?, ?, ?)",
                   (group, partition, offset))
'''

FILES['produce.py'] = r'''"""Send synthetic events to the simulated log.

    python produce.py morning     (60 events)
    python produce.py noon        (60 more)

Every event says when it HAPPENED. The network decides when it arrives.
"""
import random
import sys

import log_sim
import shop

BATCHES = {"morning": (0, 600), "noon": (60, 660)}


def make_events(name):
    """60 events, one a minute. Some arrive a little late, one very late."""
    first, start = BATCHES[name]
    pick = random.Random(name).random
    events = []
    for n in range(60):
        delay = int(pick() * 9) if n % 5 == 0 else 0
        if n == 14:
            delay = 40  # a phone without a signal
        events.append({"event_id": f"E-{first + n + 1:03}",
                       "customer": f"C-{int(pick() * 12) + 1:02}",
                       "cents": shop.PRICES[int(pick() * 6)],
                       "happened": start + n, "arrives": start + n + delay})
    events.sort(key=lambda event: (event["arrives"], event["event_id"]))
    for at, event in enumerate(events):
        event["arrived_as"] = first + at
    return events


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in BATCHES:
        print("Usage: python produce.py morning|noon")
        return 2
    known = {event["event_id"] for event in log_sim.everything()}
    events = [event for event in make_events(sys.argv[1])
              if event["event_id"] not in known]
    log_sim.append(events)
    print(f"Sent {len(events)} events to the LOCAL SIMULATION, not to Kafka")
    for partition in range(log_sim.PARTITIONS):
        print(f"Partition {partition}: {len(log_sim.read(partition))} events")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['follow.py'] = r'''"""Every event of one customer: python follow.py C-07"""
import sys

import log_sim


def main():
    if len(sys.argv) != 2:
        print("Usage: python follow.py CUSTOMER")
        return 2
    for partition in range(log_sim.PARTITIONS):
        for offset, event in enumerate(log_sim.read(partition)):
            if event["customer"] == sys.argv[1]:
                print(f"partition {partition}, offset {offset:>2}: "
                      f"{event['event_id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['consume.py'] = r'''"""Read the log for one group, and keep a running total.

    python consume.py --group reports
    python consume.py --group reports --crash   (practice: a power cut)
"""
import argparse
import os
import sqlite3
import sys
from contextlib import closing

import log_sim
import shop
import stream

LIMIT = 10


def connect():
    db = sqlite3.connect("results.db", timeout=30)
    db.execute("CREATE TABLE IF NOT EXISTS counted (team TEXT, event_id TEXT, "
               "cents INTEGER)")
    return db


def count_batch(group, batch, tally):
    """Add a batch to the total of the group, in one transaction."""
    with closing(connect()) as db, db:
        seen = {row[0] for row in db.execute(
            "SELECT event_id FROM counted WHERE team = ?", (group,))}
        fresh = stream.fresh_only(batch, seen)
        if fresh is None:
            fresh = batch  # step three is not written yet: count everything
        tally["skipped"] += len(batch) - len(fresh)
        db.executemany("INSERT INTO counted VALUES (?, ?, ?)",
                       [(group, event["event_id"], event["cents"])
                        for event in fresh])


def report(group):
    """Compare the total of the group with the log itself."""
    with closing(connect()) as db:
        cents, count = db.execute(
            "SELECT COALESCE(SUM(cents), 0), COUNT(*) FROM counted "
            "WHERE team = ?", (group,)).fetchone()
    events = log_sim.everything()
    truth = sum(event["cents"] for event in events)
    print(f"Total   : {shop.money(cents)} from {count} events")
    print(f"The log : {shop.money(truth)} from {len(events)} events")
    good = (cents, count) == (truth, len(events))
    print(f"Result  : {'CORRECT' if good else 'WRONG'}")
    return 0 if good else 1


def main():
    parser = argparse.ArgumentParser(description="A simulated consumer")
    parser.add_argument("--group", required=True)
    parser.add_argument("--crash", action="store_true")
    parser.add_argument("--members", type=int, default=0,
                        help="used by group.py: size of the group")
    parser.add_argument("--index", type=int, default=0,
                        help="used by group.py: number of this member")
    options = parser.parse_args()
    group, tally = options.group, {"read": 0, "skipped": 0}
    partitions = list(range(log_sim.PARTITIONS))
    if options.members:
        partitions = stream.assign(partitions, options.members, options.index)
    for partition in partitions:
        log = log_sim.read(partition)

        def commit(offset):
            if options.crash:
                print("Power cut after the work, before the commit",
                      flush=True)
                os._exit(1)
            log_sim.commit(group, partition, offset)

        while True:
            offset = log_sim.committed(group, partition)
            batch = shop.built(stream.poll(log, offset, LIMIT), "Poll")
            if not batch:
                break
            tally["read"] += len(batch)
            stream.handle(batch, offset,
                          lambda events: count_batch(group, events, tally),
                          commit)
            if log_sim.committed(group, partition) == offset:
                raise shop.NotBuilt(f"Read {len(batch)} events from partition "
                                    f"{partition}. Handle: not built yet")
    print(f"Group {group}: read {tally['read']}, "
          f"skipped {tally['skipped']} seen before")
    return 0 if options.members else report(group)


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['lag.py'] = r'''"""How far behind is a group? python lag.py reports"""
import sys

import log_sim


def main():
    if len(sys.argv) != 2:
        print("Usage: python lag.py GROUP")
        return 2
    total = 0
    for partition in range(log_sim.PARTITIONS):
        end = len(log_sim.read(partition))
        place = log_sim.committed(sys.argv[1], partition)
        total += end - place
        print(f"Partition {partition}: at {place:>2} of {end:>2}")
    print(f"Lag        : {total} events")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['windows.py'] = r'''"""Orders in every ten minutes.

    python windows.py               (by arrival, and by the time it happened)
    python windows.py --allow 10    (close windows, waiting ten minutes)
"""
import argparse
import sys
from collections import Counter

import log_sim
import shop
import stream

SIZE = 10


def clock(minute):
    return f"{minute // 60:02}:{minute % 60:02}"


def main():
    parser = argparse.ArgumentParser(description="Tumbling windows")
    parser.add_argument("--allow", type=int)
    options = parser.parse_args()
    events = log_sim.everything()
    if options.allow is None:
        arrived, happened = Counter(), Counter()
        for event in events:
            start = shop.built(stream.window_start(event["happened"], SIZE),
                               "Window")
            happened[start] += 1
            arrived[stream.window_start(event["arrives"], SIZE)] += 1
        print("Window   arrived  happened")
        for start in sorted(happened):
            print(f"{clock(start)}    {arrived[start]:>7}  {happened[start]:>8}")
        return 0
    counts, done, late, newest = Counter(), {}, [], 0
    for event in events:
        start = shop.built(stream.window_start(event["happened"], SIZE),
                           "Window")
        if start in done:
            late.append(event["event_id"])
            continue
        counts[start] += 1
        newest = max(newest, event["happened"])
        for ready in shop.built(stream.closed_windows(
                sorted(counts), newest, options.allow, SIZE), "Closing"):
            done[ready] = counts.pop(ready)
    print(f"Waiting  : {options.allow} minutes behind the newest event")
    print(f"Closed   : {len(done)} windows, {sum(done.values())} events")
    print(f"Open     : {len(counts)} windows, {sum(counts.values())} events")
    print(f"Too late : {len(late)} {' '.join(late)}".rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['group.py'] = r'''"""Several consumer processes share the partitions: python group.py 2

The processes are real, on this computer. The broker is the simulation.
"""
import subprocess
import sys

import consume
import log_sim
import shop
import stream


def main():
    if len(sys.argv) != 2 or not sys.argv[1].isdigit() or sys.argv[1] == "0":
        print("Usage: python group.py MEMBERS")
        return 2
    members, group = int(sys.argv[1]), f"team-of-{sys.argv[1]}"
    for index in range(members):
        mine = shop.built(stream.assign(list(range(log_sim.PARTITIONS)),
                                        members, index), "Assign")
        text = ", ".join(map(str, mine)) or "nothing, this member waits"
        print(f"Member {index}: partitions {text}" if mine
              else f"Member {index}: {text}")
    running = [subprocess.Popen(
        [sys.executable, "consume.py", "--group", group, "--members",
         str(members), "--index", str(index)], stdout=subprocess.PIPE,
        text=True) for index in range(members)]
    for index, process in enumerate(running):
        print(f"Member {index}: {process.communicate()[0].strip()}")
    return consume.report(group)


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['.vscode/settings.json'] = r'''{
  "editor.quickSuggestions": {"other": "off", "comments": "off", "strings": "off"},
  "editor.suggestOnTriggerCharacters": false,
  "editor.acceptSuggestionOnEnter": "off",
  "editor.parameterHints.enabled": false,
  "editor.inlineSuggest.enabled": false,
  "editor.autoClosingBrackets": "never",
  "editor.autoClosingQuotes": "never",
  "editor.formatOnSave": false,
  "files.autoSave": "off"
}
'''


def write_tree(folder):
    """Write a clean source tree. The folder must not exist yet."""
    folder.mkdir(parents=True)
    for name, text in FILES.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Prepare lecture 43")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-43")
    parser.add_argument("--reset", action="store_true",
                        help="delete the project and start again from p01")
    options = parser.parse_args()
    version = platform.python_version()
    print(f"Python {version}" + ("" if version == TESTED else
          f": NOTE, this lecture was tested with Python {TESTED} only"))
    folder = Path(options.root) / FOLDER
    if folder.exists():
        if not options.reset:
            print(f"{FOLDER} exists already. Continue working in it.")
            print("To delete it and start again from p01, add --reset.")
            return 1
        shutil.rmtree(folder)
    write_tree(folder)
    print(f"Wrote a clean source tree: {len(FILES)} files")
    print(f"Ready: cd {FOLDER}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
