"""Part one: six small decisions behind every distributed job."""
import zlib


def split(rows, parts):
    """Cut the rows into equal chunks, one for every worker."""
    chunks = None
    # deal the rows like cards
chunks = [rows[n::parts] for n in range(parts)]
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
