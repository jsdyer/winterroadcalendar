"""Generate a search-readable route record, site map and export from the same archive as the chart."""
import csv
from datetime import date
from html import escape
import json
from statistics import median
from urllib.parse import urlencode
from xml.etree.ElementTree import Element, SubElement, tostring



def winter(year):
    return f"{year}–{str(int(year)+1)[-2:]}"


def shown(value):
    return date.fromisoformat(value).strftime("%b %d, %Y").replace(" 0", " ") if value else "Unavailable"


def note(record, source):
    opened, closed, days, status = record
    if status == "missing":
        return "Dates unavailable."
    if status.startswith("marker:"):
        return source["marker_notes"][status.split(":", 1)[1]]
    if status == "outside-season":
        return "Dates outside the labelled winter or out of order. Source entries retained. Interval omitted from chart."
    if status == "duration-differs":
        span = (date.fromisoformat(closed) - date.fromisoformat(opened)).days
        return f"Source reports {days} days. Dates are {span} days apart."
    return ""


def route_links(routes, prefix):
    groups = {}
    for slug, route in routes.items():
        link = f'<li><a href="{prefix}{slug}/">{escape(route["name"])}</a></li>'
        groups.setdefault(route["category"], []).append(link)
    return "".join(f"<div><h3>{escape(category)}</h3><ul>{''.join(links)}</ul></div>" for category, links in groups.items())


def guide(tool, title, description, path, prefix, content):
    url = "https://coolcode.ca" + tool["url"] + path
    markup = {"@context":"https://schema.org","@type":"CollectionPage","name":title,"description":description,"url":url,
              "isPartOf":{"@type":"WebSite","name":"CoolCode","url":"https://coolcode.ca/"}}
    structured = json.dumps(markup, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · CoolCode</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{escape(url)}"><meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:url" content="{escape(url)}"><meta property="og:type" content="website">
<link rel="stylesheet" href="{prefix}style.css"><link rel="icon" href="{prefix}favicon.svg"><script type="application/ld+json">{structured}</script>
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></head><body data-tool-id="{escape(tool['id'])}">
<header class="mast"><a class="brand" href="https://coolcode.ca/">CoolCode<span>.ca</span></a><a href="{prefix}">Winter Road Calendar</a></header>
<main class="guide">{content}<p class="note">Historical records from the NWT Bureau of Statistics and GNWT Department of Infrastructure. For present travel conditions, consult <a href="https://drivenwt.ca/">DriveNWT</a>.</p><p><a href="{prefix}#sources">Source notes and download</a> · <a href="https://www.statsnwt.ca/en/node/1073">Original workbook</a></p></main>
<footer><a href="https://coolcode.ca/">CoolCode.ca</a><a href="https://coolcode.ca/report/?tool={escape(tool['id'])}">Report an issue</a></footer></body></html>"""


def generate(stage, tool):
    archive = json.loads((stage / "data/history.json").read_text())
    routes, source = archive["routes"], archive["source"]
    seasons = sorted({year for route in routes.values() for year in route["seasons"]})
    period = f"{winter(seasons[0])} to {winter(seasons[-1])}"
    records = [(slug, year, record) for slug, route in routes.items() for year, record in route["seasons"].items()]
    dated = sum(bool(record[0]) for _, _, record in records)
    count = f"{len(routes)} routes across {len(seasons)} winters, {period}."
    canonical = "https://coolcode.ca" + tool["url"]
    data_dir = stage / "data"
    (data_dir / "status.json").write_text(json.dumps(dict(issued=source["issued"], routes=len(routes), dated_records=dated, route_seasons=len(records)))+"\n")
    with (data_dir / "winter-road-seasons.csv").open("w", newline="",encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["route", "workbook_route", "worksheet", "season", "opening_date", "closing_date", "reported_days", "status", "note"])
        for slug, year, record in records:
            route = routes[slug]
            writer.writerow([route["name"],route["source_name"],route["category"],winter(year),*record,note(record,source)])

    index = stage / "index.html"
    page = index.read_text().replace("<!-- route-directory -->",route_links(routes,"results/")).replace("<!-- archive-summary -->",count)
    page = page.replace("<!-- source-description -->", f"The NWT Bureau of Statistics issued this Department of Infrastructure series on {shown(source['issued'])}. It contains {dated} dated route-seasons.")
    reference_path = stage / "data/reference-status.json"
    reference_note = ""
    if reference_path.is_file():
        reference = json.loads(reference_path.read_text(encoding="utf-8"))
        reference_note = (
            '<p><strong>Newer GNWT Infrastructure reference.</strong> '
            f'<a href="{escape(reference["workbook"], quote=True)}">Historical dates through {escape(reference["latest_winter"])} (XLSX)</a>, '
            f'issued {shown(reference["issued"])}. '
            f'<a href="{escape(reference["index"], quote=True)}">Publisher’s index</a>. '
            'The paired winters use this Infrastructure edition. The full calendar and CSV retain the Bureau of Statistics edition.</p>'
        )
    page = page.replace("<!-- infrastructure-reference -->", reference_note)
    if "mackenzie-river-crossing-at-tsiigehtchic" in routes:
        records_here = routes["mackenzie-river-crossing-at-tsiigehtchic"]["seasons"]
        year, (op, cl, days, _) = next((y,r) for y,r in sorted(records_here.items(),reverse=True) if r[3]=="recorded")
        page = page.replace("Choose a route for its complete year-by-year record.",f"The Mackenzie crossing at Tsiigehtchic opened {shown(op)} and closed {shown(cl)} in {winter(year)}, a reported {days} days.")
    dataset = {"@context":"https://schema.org","@type":"Dataset","@id":canonical+"#dataset","url":canonical+"#sources",
               "name":"Northwest Territories historical winter road opening and closing dates","description":count+" Dates, durations, source worksheet labels and notes.",
               "creator":{"@type":"Organization","name":"GNWT Department of Infrastructure"},
               "publisher":{"@type":"Organization","name":"NWT Bureau of Statistics"},"datePublished":source["issued"],
               "isBasedOn":source["landing"],"spatialCoverage":"Northwest Territories, Canada",
               "distribution":{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":canonical+"data/winter-road-seasons.csv"}}
    index.write_text(page.replace("</head>",'<script type="application/ld+json">'+json.dumps(dataset,ensure_ascii=False).replace("<","\\u003c")+"</script>\n</head>"))

    root = stage / "results"; root.mkdir()
    title = "Northwest Territories winter road and ice crossing histories"
    nav = f'<p class="place">Northwest Territories</p><h1>Route histories</h1><p>{count} Select a route to read its original opening dates, closing dates and reported days.</p><div class="directory">{route_links(routes,"")}</div>'
    (root / "index.html").write_text(guide(tool,title,count,"results/","../",nav))
    paths = ["","results/"]
    for slug, route in routes.items():
        name = route["name"]
        history = sorted(route["seasons"].items(),reverse=True)
        reported = [r[2] for _,r in history if r[3] == "recorded"]
        description = f"Opening dates, closing dates and season lengths for {name} in the Northwest Territories, {winter(history[-1][0])} to {winter(history[0][0])}."
        heading = name + " opening and closing dates"
        rows,notes = [],[]
        for year, record in history:
            annotation = note(record,source)
            if annotation:
                if annotation not in notes: notes.append(annotation)
                n = notes.index(annotation) + 1
                annotation = f' <a href="#note-{n}" aria-label="Source note {n}">[{n}]</a>'
            days = "—" if record[2] is None else str(record[2])
            rows.append(f'<tr><th scope="row">{winter(year)}</th><td>{shown(record[0])}</td><td>{shown(record[1])}</td><td>{days}{annotation}</td></tr>')
        summary = ""
        if reported:
            summary = f"<p>Across {len(reported)} seasons with internally consistent records, the median reported season length was {median(reported):g} days. The shortest was {min(reported)} days and the longest was {max(reported)}.</p>"
        if route["source_name"] != name:
            summary += f'<p class="note">The workbook spells this route “{escape(route["source_name"])}”. The display name uses the <a href="https://www.gov.nt.ca/careers/en/tsiigehtchic">GNWT community spelling</a>.</p>'
        annotations = "".join(f'<li id="note-{j}">{escape(n)}</li>' for j,n in enumerate(notes,1))
        if annotations: annotations = f"<h2>Source notes</h2><ol>{annotations}</ol>"
        query = escape(urlencode({"view":"winters","route":slug,"window":"all"}),quote=True)
        body = f'<p><a href="../">All route histories</a></p><p class="place">{escape(route["category"])} / Northwest Territories</p><h1>{escape(name)}</h1><p>{escape(description)}</p>{summary}<a class="launch" href="../../?{query}">Compare winters on the calendar</a><h2>Season records</h2><div class="tablebox"><table><thead><tr><th scope="col">Winter</th><th scope="col">Opened</th><th scope="col">Closed</th><th scope="col">Reported days</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>{annotations}'
        folder = root / slug; folder.mkdir()
        path = f"results/{slug}/"
        (folder / "index.html").write_text(guide(tool,heading,description,path,"../../",body))
        paths.append(path)
    sitemap = Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in paths: SubElement(SubElement(sitemap,"url"),"loc").text = canonical + path
    (stage / "sitemap.xml").write_bytes(tostring(sitemap,encoding="utf-8",xml_declaration=True))
