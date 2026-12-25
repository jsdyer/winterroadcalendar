import {seasonName, dateLabel, canPlot, makeAxis, rowsFor, statusNote} from "./model.mjs";

const $ = id => document.getElementById(id);
function element(name, text, cls) {
  const node = document.createElement(name);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function fillSelect(select, values) {
  select.replaceChildren(...values.map(([value,label]) => new Option(label,value)));
}
function selectOption(select, requested, fallback) {
  select.value = [...select.options].some(item => item.value === requested) ? requested : fallback;
}

function start(archive) {
  const {routes,source} = archive;
  const entries = Object.entries(routes);
  const categories = [...new Set(entries.map(([,route]) => route.category))];
  const winters = [...new Set(entries.flatMap(([,route]) => Object.keys(route.seasons)))].sort((a,b) => b-a);
  const axis = makeAxis(routes);
  const params = new URLSearchParams(location.search);
  const crossing = "mackenzie-river-crossing-at-tsiigehtchic";
  const initial = routes[crossing] ? crossing : entries[0][0];
  fillSelect($("season"), winters.map(y => [y,seasonName(y)]));
  fillSelect($("category"), [["all","All route types"],...categories.map(c => [c,c])]);
  fillSelect($("route"), [...entries].sort((a,b) => a[1].name.localeCompare(b[1].name)).map(([id,route]) => [id,route.name]));
  selectOption($("season"),params.get("season"),winters[0]);
  selectOption($("category"),params.get("type"),routes[initial].category);
  selectOption($("route"),params.get("route"),initial);
  selectOption($("window"),params.get("window"),"8");
  document.querySelector('input[value="winters"]').checked = params.get("view") === "winters";
  $("filters").hidden = false;
  let requestedId = params.get("entry") || initial;
  let requestedYear = params.get("year");
  let currentView;

  function updateAddress(row) {
    const p = new URLSearchParams();
    if (currentView.mode === "winters") {
      p.set("view","winters"); p.set("route",currentView.route); p.set("window",currentView.window);
      if (row) p.set("year",row.year);
    } else {
      p.set("season",currentView.season); p.set("type",currentView.category);
      if (row) p.set("entry",row.id);
    }
    const url = new URL(location.href);
    url.search = p.toString();
    if (url.hash==="#winters") url.hash="calendar";
    history.replaceState(null,"",url);
  }
  function selectRow(row,button,writeAddress) {
    for (const item of $("plot").querySelectorAll("button")) item.setAttribute("aria-pressed",String(item === button));
    $("detail").hidden = false;
    $("detail-context").textContent = row.route.category + " · " + seasonName(row.year);
    $("detail-title").textContent = row.route.name;
    $("route-history").href = "./results/" + row.id + "/";
    $("detail-note").textContent = statusNote(row.record,source.marker_notes);
    $("detail-note").hidden = !$("detail-note").textContent;
    const [opened,closed,days] = row.record;
    const facts = [["Opened",dateLabel(opened)],["Closed",dateLabel(closed)],["Reported days",days ?? "Unavailable"]];
    $("facts").replaceChildren(...facts.map(([title,value]) => {
      const group = element("div"); group.append(element("dt",title),element("dd",String(value))); return group;
    }));
    requestedId = row.id; requestedYear = row.year;
    if (writeAddress) updateAddress(row);
  }
  function render(writeAddress=true) {
    const mode = document.querySelector('input[name="mode"]:checked').value;
    const across = mode === "routes";
    $("season-field").hidden = $("category-field").hidden = !across;
    $("route-field").hidden = $("window-field").hidden = across;
    currentView = {mode,season:$("season").value,category:$("category").value,route:$("route").value,window:$("window").value};
    const rows = rowsFor(routes,currentView);
    $("plot-scope").textContent = across ? seasonName(currentView.season) + " winter" : "One route through time";
    $("chart-title").textContent = across ? (currentView.category === "all" ? "All route types" : currentView.category) : routes[currentView.route].name;
    const count = rows.filter(row => canPlot(row.record)).length;
    $("status").textContent = across ? count + " dated intervals across " + rows.length + " routes." : count + " dated intervals across " + rows.length + " winters.";
    const plot = $("plot");
    plot.replaceChildren();
    const header = element("div",undefined,"axis");
    header.setAttribute("aria-hidden","true");
    const scale = element("div",undefined,"scale");
    for (const tick of axis.ticks) {
      const mark = element("span",tick.label);
      mark.style.left = tick.pct + "%"; scale.append(mark);
    }
    header.append(element("span",across ? "Route" : "Winter"),scale,element("span","Reported days"));
    plot.append(header);
    const selected = rows.find(row => across ? row.id === requestedId : row.year === requestedYear) || rows[0];
    let selectedButton;
    for (const row of rows) {
      const button = element("button",undefined,"plot-row");
      button.type = "button";
      const [opened,closed,days,status] = row.record;
      button.setAttribute("aria-label",row.name + ", " + (opened ? dateLabel(opened) + " to " + dateLabel(closed) + ", " + days + " reported days." : "No dates.") + " " + statusNote(row.record,source.marker_notes));
      const track = element("span",undefined,"track");
      track.setAttribute("aria-hidden","true");
      for (const tick of axis.ticks) {
        const line = element("span",undefined,tick.label === "Jan" ? "tick year" : "tick");
        line.style.left = tick.pct + "%"; track.append(line);
      }
      if (canPlot(row.record)) {
        const bar = element("span",undefined,"bar");
        bar.style.left = axis.position(opened) + "%";
        bar.style.width = (axis.position(closed) - axis.position(opened)) + "%";
        track.append(bar);
      } else {
        const note = status === "outside-season" ? "Date conflict" : status.startsWith("marker:") ? "Source footnote" : "No dates";
        track.append(element("span",note,"issue"));
      }
      button.append(element("span",row.name,"row-name"),track,element("span",days === null ? "—" : String(days) + (status !== "recorded" ? "*" : ""),"days"));
      button.addEventListener("click",() => selectRow(row,button,true));
      plot.append(button);
      if (row === selected) selectedButton = button;
    }
    if (selected) selectRow(selected,selectedButton,writeAddress);
    else { $("detail").hidden = true; if (writeAddress) updateAddress(); }
  }
  $("filters").addEventListener("change",() => render());
  render(false);
}

try {
  const response = await fetch(new URL("./data/history.json",import.meta.url));
  if (!response.ok) throw new Error("Unavailable archive");
  start(await response.json());
} catch {
  $("status").textContent = "The interactive calendar could not load. The route histories below contain all published dates.";
}


// A new edition can fail independently of the original calendar.
try {
  const reference=await fetch(new URL('./data/reference-status.json',import.meta.url));
  if(!reference.ok)throw new Error('Reference unavailable');
  const {archive}=await reference.json();
  if(!/^infrastructure-\d{4}-\d{2}-\d{2}\.json$/.test(archive))throw new Error('No reviewed archive');
  const [response,{mount}]=await Promise.all([fetch(new URL('./data/'+archive,import.meta.url)),import('./winters.mjs')]);
  if(!response.ok)throw new Error('Missing workbook');
  mount(await response.json());
} catch {
  if (new URLSearchParams(location.search).has('pair')) {
    const note=element('p','The comparison could not load. The separate calendar below uses the Bureau of Statistics edition.');
    $('calendar').before(note);
  }
}
