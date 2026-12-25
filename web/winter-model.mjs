const day=86400000;
function stamp(iso){
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso)) return;
  const t=Date.parse(iso);
  if (Number.isFinite(t)&&new Date(t).toISOString().startsWith(iso))return t;
}
export function interval(year,[open,close,row]){
  const a=stamp(open), b=stamp(close);
  if(!(a>=Date.UTC(+year,6,1) && b>a && b<Date.UTC(+year+1,6,1)))return null;
  return {year:String(year),open,close,row,days:(b-a)/day};
}
// Anchor the winter axis to a leap year for month/day alignment only.
export function position(date){
  return (Date.UTC(+(date.slice(5,7))>=7?1999:2000,+date.slice(5,7)-1,+date.slice(-2))-Date.UTC(1999,6,1))/day;
}
export function comparisonIndex(routes){
  const result={close:[],open:[],length:[]};
  for(const [code,route] of Object.entries(routes)){
    const rows=Object.entries(route.seasons).map(([year,row])=>interval(year,row)).filter(Boolean)
      .sort((a,b)=>a.year.localeCompare(b.year));
    rows.forEach((a,i)=>{
      for(const b of rows.slice(i+1)){
        const id=[code,a.year,b.year].join('.');
        for(const kind of ['open','close','length']){
          const equal=kind==='length'?a.days===b.days:a[kind].slice(5)===b[kind].slice(5);
          if (!equal)continue;
          const gap=kind==='length'?Math.abs(position(a.open)-position(b.open)):Math.abs(a.days-b.days);
          result[kind].push({a,b,id,code,gap});
        }
      }
    });
  }
  for(const list of Object.values(result))list.sort((a,b)=>b.gap-a.gap||a.id.localeCompare(b.id));
  return result;
}
export function pick(index,params){
  const kind=params.get('match'),id=params.get('pair');
  const mode=Object.hasOwn(index,kind)&&index[kind].length?kind:Object.keys(index).find(k=>index[k].length);
  if(!mode)return null;
  const list=index[mode];
  const selected=list.find(r=>r.id===id);
  const chosen=selected||list.find(r=>r.id==='D.1997.2003')||list[0];
  return {mode,chosen,missing:!!((kind && kind!==mode)||(id&&!selected))};
}
