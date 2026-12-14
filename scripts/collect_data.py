#!/usr/bin/env python3
"""Collect and validate national BLS employment data for ECON 8320."""

import csv
import json
import math
import sys
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Project configuration
START_YEAR = 2024
CURRENT_YEAR = datetime.now().year

API_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "bls_seven_series.csv"

SERIES = {
    "CES0000000001": "Total nonfarm payroll employment",
    "LNS14000000": "Unemployment rate",
    "LNS11300000": "Labor force participation rate",
    "CES9000000001": "Total government employment",
    "CES9091000001": "Federal government employment",
    "CES9092000001": "State government employment",
    "CES9093000001": "Local government employment",
}

FIELDS = [
    "series_id",
    "series_name",
    "date",
    "value",
    "unit",
]

MONTHS = {f"M{i:02d}" for i in range(1, 13)}


def fetch_data(start_year, end_year):
    """Request employment data from the BLS Public API."""

    payload = json.dumps({
        "seriesid": list(SERIES),
        "startyear": str(start_year),
        "endyear": str(end_year),
    }).encode("utf-8")

    request = Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "ECON8320-BLS-Dashboard/1.0",
        },
        method="POST",
    )

    print(f"Requesting BLS data: {start_year}-{end_year}")

    with urlopen(request, timeout=60) as response:
        result = json.load(response)

    if result.get("status") != "REQUEST_SUCCEEDED":
        raise ValueError(
            f"BLS API error: {result.get('message')}"
        )

    return result


def process_data(result):
    """Convert the BLS response into structured monthly observations."""

    rows = []

    for series in result.get("Results", {}).get("series", []):
        sid = series["seriesID"]

        if sid not in SERIES:
            raise ValueError(f"Unexpected series: {sid}")

        for observation in series.get("data", []):

            period = observation.get("period")

            if period not in MONTHS:
                continue

            raw_value = str(observation["value"]).strip()

            if raw_value in {"-", "--", "", "N/A", "NA"}:
                print(
                    f"WARNING: Unavailable observation | "
                    f"{sid} | {observation['year']}-{period[1:]} | "
                    f"Value: {raw_value!r}"
                )
                continue

            value = float(raw_value)

            if not math.isfinite(value):
                raise ValueError(f"Invalid numeric value: {sid}")

            if value < 0:
                raise ValueError(f"Negative value: {sid}")

            if sid.startswith("LNS") and value > 100:
                raise ValueError(f"Invalid percentage: {sid}")

            rows.append({
                "series_id": sid,
                "series_name": SERIES[sid],
                "date": f"{observation['year']}-{period[1:]}",
                "value": observation["value"],
                "unit": (
                    "percent"
                    if sid.startswith("LNS")
                    else "thousands of jobs"
                ),
            })

    return rows


def validate_data(rows):
    """Check completeness, uniqueness, and historical coverage."""

    if not rows:
        raise ValueError("No observations were retrieved.")

    returned = {row["series_id"] for row in rows}
    missing = set(SERIES) - returned

    if missing:
        raise ValueError(f"Missing BLS series: {sorted(missing)}")

    keys = [
        (row["series_id"], row["date"])
        for row in rows
    ]

    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate observations detected.")

    # Protect previously collected historical observations.
    if OUTPUT_FILE.exists():
        with OUTPUT_FILE.open(
            encoding="utf-8", newline=""
        ) as file:
            previous_keys = {
                (row["series_id"], row["date"])
                for row in csv.DictReader(file)
                if row["value"].strip() not in {"-", "--", "", "N/A", "NA"}
            }

        lost_keys = previous_keys - set(keys)

        if lost_keys:
            raise ValueError(
                f"Update would remove {len(lost_keys)} "
                "previously collected observations."
            )

    for sid, name in SERIES.items():

        observations = sorted(
            [row for row in rows if row["series_id"] == sid],
            key=lambda row: row["date"],
        )

        dates = {row["date"] for row in observations}
        latest = observations[-1]

        expected_dates = {
            f"{year}-{month:02d}"
            for year in range(START_YEAR, CURRENT_YEAR + 1)
            for month in range(1, 13)
            if f"{year}-{month:02d}" <= latest["date"]
        }

        missing_dates = expected_dates - dates

        if missing_dates:
            print(
                f"WARNING: {sid} missing months: "
                f"{sorted(missing_dates)}"
            )

        if len(observations) < 12:
            raise ValueError(
                f"Insufficient historical data for {sid}"
            )

        print(
            f"{name}: {len(observations)} observations | "
            f"Latest: {latest['date']} = {latest['value']}"
        )

    print("Data validation completed.")


def save_data(rows):
    """Safely replace the CSV after validation."""

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    rows.sort(
        key=lambda row: (row["series_id"], row["date"])
    )

    temporary_file = OUTPUT_FILE.with_suffix(".tmp")

    with temporary_file.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    temporary_file.replace(OUTPUT_FILE)

    print(f"\nSaved {len(rows)} observations.")
    print(f"Output: {OUTPUT_FILE}")


def main():
    """Run the complete data collection pipeline."""

    rows = []

    # Request no more than three calendar years at a time.
    for start_year in range(START_YEAR, CURRENT_YEAR + 1, 3):

        end_year = min(start_year + 2, CURRENT_YEAR)

        result = fetch_data(start_year, end_year)
        rows.extend(process_data(result))

    validate_data(rows)
    save_data(rows)


if __name__ == "__main__":

    try:
        main()

    except (
        HTTPError,
        URLError,
        TimeoutError,
        ValueError,
        KeyError,
        OSError,
    ) as error:

        sys.exit(f"Data collection failed: {error}")
