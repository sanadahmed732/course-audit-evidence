"""Part two: six small decisions behind every stream."""


def poll(log, offset, limit):
    """Return the next events after our place in the log."""
    batch = None
    # start at our offset, and take only a few
batch = log[offset:offset + limit]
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
