export function seasonName(year) {
  return String(year) + "–" + String(Number(year) + 1).slice(-2);
}

export function dateLabel(value) {
  return value ? new Intl.DateTimeFormat("en-CA", {month:"short", day:"numeric", year:"numeric", timeZone:"UTC"}).format(new Date(value + "T12:00:00Z")) : "Unavailable";
}

export function canPlot(record) {
  return record[3] === "recorded" || record[3] === "duration-differs";
}

function calendarDay(iso) {
  const [, month, day] = iso.split("-").map(Number);
  // A leap winter gives February 29 its own position in every comparison.
  return Date.UTC(month >= 7 ? 1999 : 2000, month - 1, day) / 86400000;
}

export function makeAxis(routes) {
  const values = Object.values(routes).flatMap(route => Object.values(route.seasons)).filter(canPlot);
  const positions = values.flatMap(([opened, closed]) => [calendarDay(opened), calendarDay(closed)]);
  const months = Array.from({length:13}, (_, i) => Date.UTC(1999, 6 + i, 1) / 86400000);
  const first = months.findLastIndex(day => day <= Math.min(calendarDay("1999-10-01"), ...positions));
  const last = months.findIndex(day => day > Math.max(calendarDay("2000-05-31"), ...positions));
  const width = months[last] - months[first];
  const pct = day => 100 * (day - months[first]) / width;
  return {
    ticks: months.slice(first,last).map(day => ({pct:pct(day), label:new Intl.DateTimeFormat("en-CA", {month:"short",timeZone:"UTC"}).format(new Date(day * 86400000))})),
    position: iso => pct(calendarDay(iso))
  };
}

export function rowsFor(routes, view) {
  if (view.mode === "winters") {
    const route = routes[view.route];
    if (!route) return [];
    const seasons = Object.keys(route.seasons).sort((a,b) => b-a);
    const shown = view.window === "all" ? seasons : seasons.slice(0, Number(view.window));
    return shown.map(year => ({id:view.route, year, route, name:seasonName(year), record:route.seasons[year]}));
  }
  return Object.entries(routes)
    .filter(([,route]) => (view.category === "all" || route.category === view.category) && route.seasons[view.season])
    .map(([id,route]) => ({id, year:view.season, route, name:route.name, record:route.seasons[view.season]}));
}

export function statusNote(record, markers) {
  const status = record[3];
  if (status === "missing") return "The workbook marks this season’s dates as unavailable.";
  if (status.startsWith("marker:")) return markers[status.slice(7)] || "The workbook supplies a footnote for this season.";
  if (status === "outside-season") return "The workbook’s dates fall outside the labelled winter or are out of order. The original entries are shown here and excluded from the timeline.";
  if (status === "duration-differs") {
    const elapsed = (Date.parse(record[1]) - Date.parse(record[0])) / 86400000;
    return "The workbook reports " + record[2] + " days. The two dates are " + elapsed + " days apart.";
  }
  return "";
}
