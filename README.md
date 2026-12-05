# Winter Road Calendar

Explore reported opening dates, closing dates and durations for historical Northwest Territories winter roads, ice roads, river crossings and a private mining road. [Open Winter Road Calendar](https://coolcode.ca/winterroadcalendar/).

<!-- coolcode:guide -->
Compare routes in one winter, or read one crossing across winters. Each route guide lists the original dates and flags missing or inconsistent records.
<!-- /coolcode:guide -->

The calendar uses the four worksheets in the [NWT Bureau of Statistics workbook](https://www.statsnwt.ca/en/node/1073), published August 31, 2025, from GNWT Department of Infrastructure records. Its 1993–94 through 2024–25 edition has 544 route-seasons across 17 routes. The downloadable CSV preserves the route names, both dates, reported day counts and source exceptions. The workbook source is © Government of the Northwest Territories. [Terms of use](https://www.gov.nt.ca/en/terms).

## Reading the calendar

Each bar measures the interval between the two dates on a common seasonal calendar with a slot for February 29. Select a row to read the exact dates and the publisher's day count. Real intervals may include temporary restrictions or interruptions. Check [DriveNWT](https://www.inf.gov.nt.ca/en/services/highway-conditions-map-drivenwt) for current information.

The edition includes 511 internally consistent records, 24 unavailable entries, four Whatì highway footnotes, four date conflicts and one disagreement between the dates and the published duration. The four date conflicts have no bar. The Nahanni Butte 2024–25 bar follows its dates and preserves the reported 111 days. Route statistics omit inconsistent entries. If a workbook cell says “..”, the data is unavailable. The Whatì footnote identifies the all-season highway opening. The Mackenzie crossing label uses GNWT's spelling of Tsiigehtchic; the workbook spelling is retained in the CSV.

The browser filters a bundled snapshot. Shared URLs contain the selected view. No location permission, account or third-party lookup is required.

GNWT Infrastructure separately publishes a [PDF of historical opening and closing dates through 2025–26](https://www.inf.gov.nt.ca/sites/inf/files/resources/historical_open_and_close_dates_of_winter_roads_ice_roads_and_ice_crossings_2026_0.pdf), updated November 17, 2026. [Its index](https://www.inf.gov.nt.ca/en/services/highways-ferries-and-winter-roads/winter-roads-average-openclose-dates) is checked monthly for the reviewed PDF link. The calendar and CSV draw from the Bureau of Statistics workbook. The `checked_at` field in `web/data/reference-status.json` records successful link verification independently of either source edition.

Run the **Browser tool · Check and publish** workflow on `main`, or run `python3 scripts/check_reference.py` locally, to verify the Infrastructure link sooner. If GNWT changes the PDF link, review the new coverage and update `infrastructure_reference` in `config/source.json`. Retain the previously verified metadata until the publisher's new reference passes the check. The workbook import remains a separate, manual process.

## Expand or customize

The offline build reads `web/data/history.json`. In `config/source.json`, set `landing`, `workbook` and `issued` to the official metadata for a new edition. For an extra listed sheet, append its exact name to `sheets`, for example `"Additional Roads"` if the publisher adds such a worksheet. New columns and seasons using the existing Open/Close/Days structure are discovered automatically. Put verified spelling aliases under `display_names` and a publisher's footnote text under its literal `marker_notes` key. Inspect changed source footnotes and years before committing a replacement snapshot.

Install the import-only dependency and read the selected edition:

```sh
python3 -m pip install 'openpyxl>=3.1,<4'
python3 scripts/import_workbook.py
# Or import the same official file from disk
python3 scripts/import_workbook.py --file /path/to/workbook.xlsx
```

Inspect the source checksum, data diff and any flagged dates. A partial workbook or an unrecognized date format fails the import. Ordinary pushes build and deploy the reviewed snapshot without fetching a different edition.

```sh
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m pip install -r tests/browser-requirements.txt
python3 -m playwright install chromium
python3 tests/browser_smoke.py
python3 -m http.server 8000 --directory dist
```

Push the validated sources and snapshot to `main`. The Pages workflow rebuilds the static calendar, all route guides, the sitemap and the CSV. [Route directory](https://coolcode.ca/winterroadcalendar/results/) · [Sitemap](https://coolcode.ca/winterroadcalendar/sitemap.xml).
