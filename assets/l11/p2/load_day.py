from batches import in_batches
from readers import read_lines
from steps import step
with step("load"):
    for batch in in_batches(read_lines("data/orders.csv"), 4):
        print(len(batch), "lines")
