# Loads the orders of one day: settings, secret, log, and a bad order that must not stop it.
import csv
import json
import logging
import os
import sys
import tomllib
from pathlib import Path


def read_config():
    return tomllib.loads(Path("config.toml").read_text(encoding="utf-8"))


def read_token():
    token = os.environ.get("SHOP_TOKEN")
    if not token:
        sys.exit("SHOP_TOKEN is not set")
    return token


def load_rows(rows, max_quantity):
    kept = []
    skipped = 0
    for row in rows:
        try:
            kept.append(keep_row(row, max_quantity))
        except Exception as error:
            skipped += 1
            logging.warning(f"Order {row['order']} skipped: {error}")
    return kept, skipped


def keep_row(row, max_quantity):
    quantity = int(row["quantity"])
    if quantity < 1 or quantity > max_quantity:
        raise ValueError(f"quantity must be 1 to {max_quantity}, not {quantity}")
    row["quantity"] = quantity
    return row

def start(config, token):
    logging.info(f"Token : {token}")
    try:
        rows = list(csv.DictReader(Path(config["orders_file"]).open(encoding="utf-8", newline="")))
    except FileNotFoundError:
        logging.error(f"No orders file: {config['orders_file']}")
        sys.exit("No orders file: " + config["orders_file"])
    kept, skipped = load_rows(rows, config["max_quantity"])
    Path("out").mkdir(exist_ok=True)
    with Path("out/loaded.jsonl").open("w", encoding="utf-8", newline="") as file:
        for row in kept:
            file.write(json.dumps(row) + "\n")
    logging.info(f"Loaded {len(kept)}, skipped {skipped}")


if __name__ == "__main__":
    settings = read_config()
    logging.basicConfig(filename=settings["log_file"], encoding="utf-8",
                        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    start(settings, read_token())
