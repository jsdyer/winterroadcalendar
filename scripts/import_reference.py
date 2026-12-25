"""Archive the date rows of the reviewed GNWT Infrastructure spreadsheet, separately from Table 108."""
import argparse
import hashlib
import json
from datetime import date, datetime
from pathlib import Path
from io import BytesIO
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[1]


def normalize(content, edition):
    from openpyxl import load_workbook
    if hashlib.sha256(content).hexdigest() != edition["sha256"]:
        raise ValueError("Workbook digest changed. Review source and layout before importing.")
    sheet = load_workbook(BytesIO(content), data_only=True).active
    if sheet.title != "Opening and closing dates":
        raise ValueError("Unexpected worksheet")
    columns = {}
    for col in range(3, 24):
        if col in (14, 18):
            continue
        letter = ascii_uppercase[col-1]
        name = " ".join(sheet.cell(2, col).value.split())
        columns[letter] = {"name": name, "seasons": {}}
    for row in range(3, sheet.max_row, 2):
        season = sheet.cell(row, 1).value
        if not season:
            break
        year = int(season[:4])
        if (season != f"{year}/{str(year+1)[-2:]}" or (sheet.cell(row, 2).value != "Open" and (season, sheet.cell(row, 2).value) != ("2016/17", "Opend"))
                or sheet.cell(row+1, 2).value != "Closed" or year in columns["D"]["seasons"]):
            raise ValueError(f"Unexpected season at row {row}")
        for letter, route in columns.items():
            dates = []
            for pos in (row, row+1):
                value = sheet[f"{letter}{pos}"].value
                if value == "N/A":
                    dates.append(None)
                elif isinstance(value, (date, datetime)):
                    dates.append(value.isoformat()[:10])
                else:
                    raise ValueError(f"Check {letter}{pos}")
            route["seasons"][year] = [*dates, row]
    if sorted(columns["D"]["seasons"]) != list(range(edition["first"],edition["last"]+1)):
        raise ValueError("Unexpected coverage")
    return {"source": edition, "sheet": sheet.title, "routes": columns}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    settings = json.loads((ROOT / "config/source.json").read_text())["infrastructure_reference"]
    archive = normalize(args.file.read_bytes(), settings)
    payload = json.dumps(archive, ensure_ascii=False, separators=(",", ":"))+"\n"
    output = ROOT / "web/data" / settings["archive"]
    if output.exists() and output.read_text() != payload:
        raise ValueError("Choose a new archive name to retain the earlier capture.")
    output.write_text(payload, encoding="utf-8")
    print("Saved", output.name, len(archive["routes"]), "route columns")
