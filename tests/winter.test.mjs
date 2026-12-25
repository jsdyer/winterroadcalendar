import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {interval,position,comparisonIndex,pick} from '../web/winter-model.mjs';
const {routes}=JSON.parse(readFileSync(new URL('../web/data/infrastructure-2026-12-16.json',import.meta.url)));
const matches=comparisonIndex(routes);
test('Calendars keep a slot for Feb 29 but measure actual intervals',()=>{
  assert.equal(position('1998-03-16'),position('2004-03-16'));
  assert.equal(interval(2003,['2004-02-28','2004-03-01']).days,2);
  assert.equal(interval(1997,['1998-02-28','1998-03-01']).days,1);
  for(const row of [[null,null],['1998-02-29','1998-03-12'],['1998-01-31','1998-01-01'],['1998-02-28','1999-03-01']])assert.equal(interval(1997,row),null);
});
test('Original dates and comparisons stay within a route and edition',()=>{
  const records=Object.values(routes).flatMap(r=>Object.entries(r.seasons));
  assert.equal(records.length,627);
  assert.equal(records.filter(([year,row])=>interval(year,row)).length,535);
  assert.deepEqual(Object.values(matches).map(v=>v.length),[358,294,174]);
  const {chosen:{a,b}}=pick(matches,new URLSearchParams());
  assert.deepEqual([a.open,a.close,a.days,b.open,b.close,b.days],['1998-02-06','1998-03-16',38,'2003-12-19','2004-03-16',88]);
  for(const [mode,list] of Object.entries(matches)) for(const pair of list) {
    const p=pick(matches,new URLSearchParams({pair:pair.id,match:mode}));
    assert.equal(p.chosen,pair);
    assert.equal(p.missing,false);
  }
  assert.ok(pick(matches,new URLSearchParams('match=__proto__&pair=bad')).missing);
  assert.equal(pick(comparisonIndex({}),new URLSearchParams()),null);
});
