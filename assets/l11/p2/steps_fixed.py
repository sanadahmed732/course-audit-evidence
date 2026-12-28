from contextlib import contextmanager
@contextmanager
def step(name):
    print("Start :", name)
    try:
        yield
    finally:
        print("End   :", name)
with step("load"):
    print("Loading")
    int("two")
