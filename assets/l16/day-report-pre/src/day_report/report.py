import pandas as pd
def by_region(rows, cities):
    table = pd.DataFrame(rows, columns=["order", "city", "amount"])
    table = table.merge(cities, on="city", how="left", validate="many_to_one")
    table["region"] = table["region"].fillna("No region")
    groups = table.groupby("region", as_index=False)
    return groups.agg(orders=("order", "count"), total=("amount", "sum"))
