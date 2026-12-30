"""Part one: six small steps from rows of text to typed columns."""
from itertools import groupby

import pyarrow as pa
import pyarrow.parquet as pq

ROW_GROUP = 20_000  # small on purpose, so that the lesson has ten groups


def to_columns(rows):
    """Turn a list of row dictionaries into {column name: list of values}."""
    columns = None
    # one list for every column name
    columns = {name: [row[name] for row in rows] for name in rows[0]}    return columns
