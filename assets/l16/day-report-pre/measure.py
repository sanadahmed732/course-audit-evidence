# Counts a made-up day, then a day twice as long, and shows the most memory each one needed.
# Run it from inside day-report: python measure.py. Screen output is ASCII only.
import random
import tracemalloc

import pandas as pd

from day_report.report import by_region

CITIES = ["Tanta", "Zifta", "Cairo", "Mansoura"]


def made_up(count):
    numbers = random.Random(16)
    for order in range(count):
        yield {"order": str(order), "city": numbers.choice(CITIES), "amount": numbers.randint(20, 500)}


cities = pd.read_csv("data/cities.csv")
by_region(made_up(100), cities)
for count in (100_000, 200_000):
    tracemalloc.start()
    report = by_region(made_up(count), cities)
    memory = tracemalloc.get_traced_memory()[1] / 1_000_000
    tracemalloc.stop()
    print(f"Orders : {report['orders'].sum()}  Memory : {memory:.0f} MB  Total : {report['total'].sum()}")
