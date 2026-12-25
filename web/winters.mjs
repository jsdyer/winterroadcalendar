import {interval,position,comparisonIndex,pick} from './winter-model.mjs';
import {seasonName,dateLabel} from './model.mjs';
const $=id=>document.getElementById(id);
const short=iso=>new Date(iso).toLocaleDateString('en-CA',{month:'long',day:'numeric',timeZone:'UTC'});
const name=(s)=>s.replace('Winter Road (Highway #1)','').trim();
const options=(field,items)=>field.replaceChildren(...items.map(([value,text])=>new Option(text,value)));

export function mount(data){
  const {routes,source}=data;
  const params=new URLSearchParams(location.search);
  const index=comparisonIndex(routes);
  const initial=pick(index,params);
  if(!initial)return;
  let {mode,chosen}=initial;
  const field=$('win-route'), years=$('win-years');
  const controls=[...$('win-kinds').querySelectorAll('button')];
  const all=Object.keys(routes).sort((a,b)=>routes[a].name.localeCompare(routes[b].name,'en-CA'));
  const archive=$('win-archive');
  options(archive,all.map(k=>[k,routes[k].name]));
  function table(){
    const col=archive.value;
    const rows=Object.entries(routes[col].seasons).sort(([a],[b])=>b-a);
    $('win-body').replaceChildren(...rows.map(([year,record])=>{
      const tr=document.createElement('tr'),entry=interval(year,record);
      const content=[seasonName(year),dateLabel(record[0]),dateLabel(record[1]),entry?entry.days:record[0]&&record[1]?'Check dates':'—',col+record[2]+'–'+col+(record[2]+1)];
      content.forEach((t,i)=>{
        const cell=document.createElement(i?'td':'th'); if(!i)cell.scope='row';
        cell.textContent=t;tr.append(cell);
      });
      if(col===chosen.code && [chosen.a.year,chosen.b.year].includes(year))tr.className='win-mark';
      return tr;
    }));
  }
  archive.onchange=table;
  $('win-file').href=source.workbook;
  $('win-origin').href=source.index;
  $('win-issued').textContent=dateLabel(source.issued);
  function draw(write){
    const {a,b,gap,code,id}=chosen;
    const group=index[mode];
    const sameLength=mode==='length';
    const low=Math.min(position(a.open),position(b.open));
    const high=Math.max(position(a.close),position(b.close));
    const date=mode==='open'?'opened':'closed';
    $('win-title').textContent=sameLength?'Both seasons lasted '+a.days+' days. What shifted?':
      'Both '+date+' on '+short(a[mode])+'. How long was each season?';
    $('win-answer').textContent=sameLength?
      (a.open.slice(5)===b.open.slice(5)?'They even started on the same calendar date.':
      'Compare the opening dates, '+short(a.open)+' and '+short(b.open)+'.'):
      (gap===0?'Both spans lasted the same number of days.':seasonName(a.days>b.days?a.year:b.year)+' had '+gap+' more '+(gap===1?'day':'days')+' between opening and closing.');
    for(const [n,v] of [a,b].entries()){
      $('win-season-'+n).textContent=seasonName(v.year);
      $('win-dates-'+n).textContent=dateLabel(v.open)+' → '+dateLabel(v.close);
      $('win-days-'+n).textContent=v.days+' days';
      const bar=$('win-bar-'+n);
      bar.style.left=100*(position(v.open)-low)/(high-low)+'%';
      bar.style.width=100*(position(v.close)-position(v.open))/(high-low)+'%';
    }
    $('win-range').textContent=short(position(a.open)<position(b.open)?a.open:b.open)+' to '+short(position(a.close)>position(b.close)?a.close:b.close);
    $('win-match-count').textContent=group.length.toLocaleString('en-CA')+' pairs across '+new Set(group.map(row=>row.code)).size+' routes';
    $('win-share').href='?pair='+id+'&match='+mode+'#winters';
    if(write){
      $('win-missing').hidden=true;
      history.replaceState(null,'',$('win-share').getAttribute('href'));
    }
    archive.value=code;
    table();
  }
  function changeRoute(){
    const list=index[mode].filter(x=>x.code===chosen.code);
    options(years,list.map(r=>[r.id,seasonName(r.a.year)+' / '+seasonName(r.b.year)]));
    years.value=chosen.id;
  }
  function setup(){
    for(const b of controls){
      b.setAttribute('aria-pressed',b.dataset.match===mode);
      b.disabled=!index[b.dataset.match].length;
    }
    options(field,all.filter(k=>index[mode].some(r=>r.code===k)).map(k=>[k,name(routes[k].name)]));
    field.value=chosen.code;changeRoute();
  }
  for(const b of controls)b.onclick=()=>{
    if(mode===b.dataset.match)return;
    mode=b.dataset.match;
    chosen=index[mode].find(x=>x.code===field.value)||index[mode][0];setup();draw(true);
  };
  field.onchange=()=>{chosen=index[mode].find(x=>x.code===field.value);changeRoute();draw(true)};
  years.onchange=()=>{chosen=index[mode].find(x=>x.id===years.value);draw(true)};
  $('win-next').onclick=()=>{
    const rows=index[mode],at=rows.indexOf(chosen);
    chosen=rows[(at+1)%rows.length];setup();draw(true);
  };
  setup();draw(false);
  $('win-missing').hidden=!initial.missing;
  const panel=$('winters'),invite=$('win-invite');
  function reveal(){
    panel.hidden=false;invite.hidden=true;
  }
  invite.onclick=()=>{reveal();$('win-title').focus({preventScroll:true});panel.scrollIntoView()};
  if(params.has('pair')||location.hash==='#winters'){reveal();panel.scrollIntoView()}
  else if(!location.search && !location.hash && matchMedia('(min-width:800px)').matches)reveal();
  else invite.hidden=false;
}
