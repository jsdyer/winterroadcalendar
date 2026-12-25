"""Verify the publisher links to the reviewed GNWT Infrastructure reference workbook."""
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import hashlib
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]


class AnchorLinks(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.urls = set()

    def handle_starttag(self, tag, attributes):
        href = dict(attributes).get("href")
        if tag == "a" and href:
            self.urls.add(urljoin(self.base, href))


def read(url, maximum):
    request = Request(url, headers={"User-Agent": "CoolCode.ca Winter Road Calendar"})
    with urlopen(request, timeout=30) as response:
        if response.geturl() != url:
            raise ValueError(f"GNWT reference moved from {url}; review the publisher's new address")
        return response.read(maximum)


def main():
    config = json.loads((ROOT / "config/source.json").read_text(encoding="utf-8"))
    reference = config["infrastructure_reference"]
    links = AnchorLinks(reference["index"])
    links.feed(read(reference["index"], 1024 * 1024).decode("utf-8"))
    if reference["workbook"] not in links.urls:
        raise ValueError("The GNWT index no longer links the reviewed workbook; review its replacement")
    if hashlib.sha256(read(reference["workbook"], 5 * 1024 * 1024)).hexdigest() != reference["sha256"]:
        raise ValueError("GNWT workbook changed. Review the new edition before advancing the check date.")

    status = {**reference, "checked_at": datetime.now(timezone.utc).date().isoformat()}
    path = ROOT / "web/data/reference-status.json"
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
    print(f"Verified the GNWT Infrastructure reference link for {reference['latest_winter']}")


if __name__ == "__main__":
    main()
