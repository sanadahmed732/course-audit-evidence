import time


def per_lookup_ms(data, wanted, reps):
    start = time.perf_counter()
    for _ in range(reps):
        wanted in data
    return (time.perf_counter() - start) * 1000 / reps


print("Lookup time in ms, one search each")
print(f"{'Items':<10}{'List':<10}{'Set':<10}{'Dict':<10}")
for size in (10000, 100000):
    items = list(range(size))
    as_set = set(items)
    as_dict = {number: number for number in items}
    wanted = -1
    reps = max(1, 2000000 // size)
    print(f"{size:<10}{per_lookup_ms(items, wanted, reps):<10.3f}"
          f"{per_lookup_ms(as_set, wanted, reps * 20):<10.3f}"
          f"{per_lookup_ms(as_dict, wanted, reps * 20):<10.3f}")
