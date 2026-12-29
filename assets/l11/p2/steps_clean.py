from contextlib import contextmanager
@contextmanager
def step(name):
    print("Start :", name)
    yield
    print("End   :", name)
