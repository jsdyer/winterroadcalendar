# Winter Road Calendar

Explore reported opening dates, closing dates and durations for historical Northwest Territories winter roads, ice roads, river crossings and a private mining road. [Open Winter Road Calendar](https://coolcode.ca/winterroadcalendar/).

<!-- coolcode:guide -->
Find two winters with the same closing date. Wrigley to Tulita closed March 16 twice, after 38 and 88 days. Check the dates in the 2026 Infrastructure workbook or explore the separate Bureau of Statistics route histories.
<!-- /coolcode:guide -->

The calendar uses the four worksheets in the [NWT Bureau of Statistics workbook](https://www.statsnwt.ca/en/node/1073), published August 31, 2025, from GNWT Department of Infrastructure records. Its 1993–94 through 2024–25 edition has 544 route-seasons across 17 routes. The downloadable CSV preserves the route names, both dates, reported day counts and source exceptions. The workbook source is © Government of the Northwest Territories. [Terms of use](https://www.gov.nt.ca/en/terms).

## Reading the calendar

Each bar measures the interval between the two dates on a common seasonal calendar with a slot for February 29. Select a row to read the exact dates and the publisher's day count. Real intervals may include temporary restrictions or interruptions. Check [DriveNWT](https://drivenwt.ca/) for current information.

The edition includes 511 internally consistent records, 24 unavailable entries, four Whatì highway footnotes, four date conflicts and one disagreement between the dates and the published duration. The four date conflicts have no bar. The Nahanni Butte 2024–25 bar follows its dates and preserves the reported 111 days. Route statistics omit inconsistent entries. If a workbook cell says “..”, the data is unavailable. The Whatì footnote identifies the all-season highway opening. The Mackenzie crossing label uses GNWT's spelling of Tsiigehtchic; the workbook spelling is retained in the CSV.

The browser filters a bundled snapshot. Shared URLs contain the selected view. No location permission, account or third-party lookup is required.

## Matching seasons

[Try the two March 16 closings](https://coolcode.ca/winterroadcalendar/?pair=D.1997.2003&match=close#winters) and switch to the same opening date or same length. The [December 16, 2026 GNWT Infrastructure workbook](https://gnwt.ca/resources/historical-open-and-close-dates-winter-roads-ice-roads-and-ice-crossings) gives dates for 19 routes over 33 winters through 2025–26. We retain all 627 entries with their original worksheet positions. Of these, 535 have dates in order within their July–June season. The comparison excludes 90 incomplete entries and two Peel River date conflicts. It subtracts dates in UTC, including February 29 when applicable. Matching categories can overlap.

Opening and closing dates can differ between editions. Colville Lake in 2000–01 has dates in the older edition and N/A in the newer one. The original calendar, CSV and route pages continue to use the Bureau of Statistics edition. No missing dates are filled from another publication.

## Expand or customize

For the separate Infrastructure comparison, review the linked workbook and update the URLs, issue date, season range, SHA-256 digest and a new dated archive filename under `infrastructure_reference` in `config/source.json`. With openpyxl installed as below, run `python3 scripts/import_reference.py /path/to/reviewed.xlsx` then `python3 scripts/check_reference.py`. Retain earlier captures. The importer recognizes the original “Opend” label for 2016–17 only. Inspect new labels and date exceptions, then update examples and tests if needed. The monthly workflow checks the listing and the actual workbook digest before advancing `checked_at`. A new edition needs review before import.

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
