"""Part two: six rules that turn a bucket into a data lake."""
import json


def is_allowed(rules, action, key):
    """Everything is refused, unless one rule allows it."""
    allowed = None
    # one rule must match both the action and the start of the key
    matches = [r for r in rules if action in r["actions"] and key.startswith(r["prefix"])]
    allowed = len(matches) > 0
    smoke =
    return allowed


def ready_days(keys, prefix):
    """Return the days whose last object, _SUCCESS, has arrived."""
    start, end = prefix + "ingest_date=", "/_SUCCESS"
    ready = None
    # the marker is the last thing a day sends
    return ready


def publish(store, bucket, pointer_key, files):
    """Point every reader to the new files, in one single put."""
    # one small object decides what readers see


def undescribed(tables, catalog):
    """Return the tables that exist in the lake and nobody described."""
    unknown = None
    # a table without an owner is the start of a swamp
    return unknown


def expired_keys(items, rule, in_use):
    """Return the old keys under the rule, but never one that is in use."""
    expired = None
    # right place, old enough, and nobody reads it now
    return expired


def monthly_cost(gigabytes, reads, price):
    """Return (storage cost, request cost) for one month."""
    storage = requests = None
    # the space you keep, and the number of times you ask
    return storage, requests
