"""Read each route block in the published NWT workbook. Requires openpyxl for import only."""
import argparse
from datetime import date, datetime
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SEASON = re.compile(r"(\d{4})/(\d{2})")


def route_id(name):
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def classify(year, opened, closed, days, markers):
    if opened == closed == days and isinstance(days, str):
        mark = days.strip()
        if mark == "..":
            return [None, None, None, "missing"]
        if mark in markers:
            return [None, None, None, "marker:" + mark]
    if not isinstance(opened, datetime) or not isinstance(closed, datetime) or not isinstance(days, int):
        raise ValueError(f"Unrecognized date fields: {(opened, closed, days)}")
    start, end = opened.date(), closed.date()
    status = "recorded"
    if not date(year, 7, 1) <= start <= end < date(year + 1, 7, 1):
        status = "outside-season"
    elif (end - start).days != days:
        status = "duration-differs"
    return [start.isoformat(), end.isoformat(), days, status]


def read_routes(book, config):
    routes = {}
    if set(book.sheetnames) != set(config["sheets"]):
        raise ValueError("Review the workbook's changed sheet list")
    for sheet_name in config["sheets"]:
        rows = list(book[sheet_name].values)
        columns = {}
        for index, row in enumerate(rows):
            if row[0] == "Date":
                columns = {}
                for column, heading in enumerate(row):
                    if heading != "Open":
                        continue
                    if row[column + 1:column + 3] != ("Close", "Days"):
                        raise ValueError("Unrecognized route block")
                    source_name = " ".join(rows[index - 1][column].split())
                    name = config["display_names"].get(source_name, source_name)
                    slug = route_id(name)
                    if slug in routes:
                        raise ValueError(f"Duplicate route {slug}")
                    columns[column] = slug
                    routes[slug] = dict(name=name, source_name=source_name, category=sheet_name, seasons={})
                if not columns:
                    raise ValueError("No route under the date header")
            season = SEASON.fullmatch(str(row[0]))
            if season:
                year = int(season[1])
                if int(season[2]) != (year + 1) % 100 or not columns:
                    raise ValueError(f"Unexpected season header {row[0]}")
                for column, slug in columns.items():
                    records = routes[slug]["seasons"]
                    if str(year) in records:
                        raise ValueError(f"Duplicate season for {slug}")
                    records[str(year)] = classify(year, *row[column:column + 3], config["marker_notes"])
    if not routes or any(not r["seasons"] for r in routes.values()):
        raise ValueError("Empty route history")
    return routes


def main():
    from openpyxl import load_workbook

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, help="Use a previously downloaded copy of the configured workbook")
    args = parser.parse_args()
    config = json.loads((ROOT / "config/source.json").read_text())
    if args.file:
        content = args.file.read_bytes()
    else:
        with urlopen(config["workbook"], timeout=45) as response:
            content = response.read()
    routes = read_routes(load_workbook(BytesIO(content), read_only=True, data_only=True), config)
    path = ROOT / "web/data/history.json"
    if path.exists():
        prior = json.loads(path.read_text())["routes"]
        for slug, route in prior.items():
            if slug not in routes or set(route["seasons"]) - routes[slug]["seasons"].keys():
                raise ValueError(f"New edition dropped records for {slug}; review before replacing the archive")
    source = dict(issued=config["issued"], landing=config["landing"], workbook=config["workbook"],
                  sha256=hashlib.sha256(content).hexdigest(), marker_notes=config["marker_notes"])
    archive = dict(source=source, routes=routes)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(archive, ensure_ascii=False, separators=(",", ":")) + "\n")
    temp.replace(path)
    print("Imported", len(routes), "routes and", sum(len(r["seasons"]) for r in routes.values()), "route-seasons")


if __name__ == "__main__":
    main()
