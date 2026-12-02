import test from "node:test";
import assert from "node:assert/strict";
import {seasonName,dateLabel,canPlot,makeAxis,rowsFor,statusNote} from "../web/model.mjs";
const routes = {river:{name:"River",category:"Ice Crossings",seasons:{"1999":["1999-12-29","2000-03-02",64,"recorded"],"2000":[null,null,null,"missing"]}},road:{name:"Road",category:"Winter Roads",seasons:{"1999":["2000-01-01","2000-03-01",60,"recorded"]}}};
test("calendar aligns New Year and leap day with ordered month ticks",()=>{
  assert.equal(seasonName(1999),"1999–00");
  const axis = makeAxis(routes);
  assert.deepEqual(axis.ticks.map(t => t.label),["Oct","Nov","Dec","Jan","Feb","Mar","Apr","May"]);
  assert.ok(axis.position("1999-12-29")<axis.position("2000-01-01"));
  assert.equal(axis.position("2000-02-29"),(axis.position("2000-02-28")+axis.position("2000-03-01"))/2);
  assert.equal(axis.position("2000-03-01"),axis.position("2001-03-01"));
});
test("comparison switches between route type and ordered route winters",()=>{
  assert.deepEqual(rowsFor(routes,{mode:"routes",season:"1999",category:"Winter Roads"}).map(r=>r.id),["road"]);
  assert.equal(rowsFor(routes,{mode:"routes",season:"1999",category:"all"}).length,2);
  assert.deepEqual(rowsFor(routes,{mode:"winters",route:"river",window:"all"}).map(r=>r.year),["2000","1999"]);
});
test("unavailable, inconsistent and footnoted seasons remain distinct",()=>{
  assert.equal(canPlot([null,null,null,"missing"]),false);
  assert.equal(canPlot(["2007-11-09","2007-05-09",-184,"outside-season"]),false);
  const record = ["2024-12-19","2025-04-10",111,"duration-differs"];
  assert.equal(canPlot(record),true);
  assert.match(statusNote(record,{}),/112 days/);
  assert.equal(statusNote([null,null,null,"marker:**"],{"**":"Highway opened."}),"Highway opened.");
  assert.match(dateLabel("2025-05-03"),/May 3, 2025/);
});
