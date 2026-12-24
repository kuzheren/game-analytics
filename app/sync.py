from datetime import date, timedelta

from app import appodeal, importer
from app.database import create_tables_if_needed

import argparse


def main():
    first_day, last_day = read_arguments()
    create_tables_if_needed()

    start = first_day
    while start <= last_day:
        end = min(start + timedelta(days=30 - 1), last_day)
        load_part(start, end)
        start = end + timedelta(days=1)


def read_arguments():
    parser = argparse.ArgumentParser(description="Cache Appodeal reports. Expected inclusive date range")
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    arguments = parser.parse_args()

    if arguments.end < arguments.start or arguments.end > date.today():
        parser.error("Don't choose after today period")

    return arguments.start, arguments.end


def load_part(start, end):
    print(f"Appodeal {start} to {end}", flush=True)
    try:
        report = appodeal.fetch(start, end)
    except appodeal.ReportError as error:
        importer.save_failure("Appodeal API", str(error))

        raise SystemExit(str(error)) from None

    result = importer.import_data("Appodeal API", report)
    print(result.message)

    if not result.success and not result.is_empty:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
