import argparse
import logging
import sys
import pandas as pd
from day_report.orders import Orders
from day_report.report import by_region
from day_report.save import save_report
from day_report.settings import read_settings


def main():
    parser = argparse.ArgumentParser(prog="day-report", description="Report the orders of one day by region")
    parser.add_argument("path", help="the orders file, CSV")
    parser.add_argument("--config", default="config.toml", help="the settings file")
    args = parser.parse_args()
    try:
        settings = read_settings(args.config)
        logging.basicConfig(filename=settings.log_file, encoding="utf-8", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
        orders = Orders(args.path, settings.max_quantity)
        report = by_region(orders.read(), pd.read_csv(settings.cities_file))
    except FileNotFoundError as error:
        sys.exit(f"No file: {error.filename}")
    save_report(report, settings.report_file)
    print(report)
    print("Kept     :", orders.kept)
    print("Rejected :", orders.rejected)
    logging.info(f"Kept {orders.kept}, rejected {orders.rejected}")
