'use strict';
const METRICS=['signups','eligible14','kyc14','activated14','successful_txns','failed_txns','volume_paise'];
const count=n=>Number(n).toLocaleString('en-IN');
const ratio=(n,d)=>d>0?n/d:null;
const pct=(n,d)=>{const r=ratio(n,d);return r===null?'—':(r*100).toFixed(1)+'%';};
const money=n=>'₹'+(n/100).toLocaleString('en-IN',{maximumFractionDigits:0});
const compactMoney=n=>n>=100000000?'₹'+(n/100000000).toFixed(2)+'M':n>=10000000?'₹'+(n/10000000).toFixed(2)+'L':money(n);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function aggregate(rows){return rows.reduce((out,row)=>{METRICS.forEach(k=>out[k]+=row[k]);return out;},Object.fromEntries(METRICS.map(k=>[k,0])));}
function filter(rows,filters){return rows.filter(r=>Object.entries(filters).every(([k,v])=>!v||r[k]===v));}
function group(rows,key){const result=new Map();for(const r of rows){if(!result.has(r[key]))result.set(r[key],[]);result.get(r[key]).push(r);}return [...result.entries()].sort(([a],[b])=>a.localeCompare(b));}
function retentionCells(rows){const result=new Map();for(const r of rows){const key=r.cohort_week+'|'+r.week;const c=result.get(key)||{eligible:0,active:0};c.eligible+=r.eligible;c.active+=r.active;result.set(key,c);}return result;}
function csv(rows){
  const keys=['cohort_week','channel','product',...METRICS];
  const field=v=>'"'+String(v).replace(/^[=+\-@\t\r]/,m=>"'"+m).replace(/"/g,'""')+'"';
  return [keys.join(','),...rows.map(r=>keys.map(k=>field(r[k])).join(','))].join('\r\n');
}
if(typeof module!=='undefined')module.exports={aggregate,ratio,pct,filter,group,retentionCells,csv};
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id), data=window.BI_DATA;
 if(!data){$('source-notice').textContent='No data snapshot loaded. Run the Python pipeline.';throw Error('Missing BI_DATA');}
 const meta=data.metadata;
 const end=new Date(meta.cutoff_date+'T00:00:00Z');end.setUTCDate(end.getUTCDate()-1);
 $('period').textContent=meta.start_date+' to '+end.toISOString().slice(0,10)+' (inclusive)';
 $('source-notice').textContent=meta.source==='synthetic demo'
  ?'SIMULATED DATA · Fictional full-period scenario (including future dates). Not actual Dhanvee results.'
  :'AUTHORIZED COHORT DATA · Review disclosure permissions before distributing this dashboard.';
 $('sidebar-source').textContent=meta.source==='synthetic demo'?'Synthetic demo':'Authorized dataset';
 const filterIds={cohort_week:'cohort',channel:'channel',product:'product'};
 for(const [key,id] of Object.entries(filterIds)){
  for(const v of [...new Set(data.segment_kpis.map(r=>r[key]))].sort()){
   const opt=document.createElement('option');opt.value=v;opt.textContent=v;$(id).append(opt);
  }
  $(id).addEventListener('change',render);
 }
 function selection(){return Object.fromEntries(Object.entries(filterIds).map(([k,id])=>[k,$(id).value]));}
 $('reset').addEventListener('click',()=>{Object.values(filterIds).forEach(id=>$(id).value='');render();});
 $('export').addEventListener('click',()=>{
  const blob=new Blob([csv(filter(data.segment_kpis,selection()))],{type:'text/csv;charset=utf-8;'});
  const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download='dhanvee-filtered-segments.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 });
 function render(){
   const f=selection(), rows=filter(data.segment_kpis,f), a=aggregate(rows), ret=filter(data.retention,f);
   $('selection').textContent=count(a.signups)+' signups · '+count(a.eligible14)+' funnel eligible';
   const cards=[
    ['Total signups',count(a.signups),count(a.eligible14)+' fully observed for funnel'],
    ['14-day KYC rate',pct(a.kyc14,a.eligible14),count(a.kyc14)+' verified / '+count(a.eligible14)+' eligible'],
    ['14-day activation',pct(a.activated14,a.eligible14),count(a.activated14)+' first successful payments'],
    ['Gross payment volume',compactMoney(a.volume_paise),money(a.volume_paise)+' · '+count(a.successful_txns)+' successful txns']
   ];
   $('kpis').innerHTML=cards.map(([l,v,s])=>'<article class="kpi"><div class="kpi-label">'+esc(l)+'</div><div class="kpi-value">'+esc(v)+'</div><p class="kpi-sub">'+esc(s)+'</p></article>').join('');
   $('funnel-chart').innerHTML=[['Eligible signups',a.eligible14],['KYC approved',a.kyc14],['First successful payment',a.activated14]].map(([label,n])=>'<div class="funnel-row"><div class="funnel-label"><span>'+label+'</span><span>'+count(n)+' <small>('+pct(n,a.eligible14)+')</small></span></div><div class="track"><div class="fill" style="width:'+((ratio(n,a.eligible14)||0)*100)+'%"></div></div></div>').join('');
   $('funnel-note').textContent='KYC → first successful payment: '+pct(a.activated14,a.kyc14)+'. '+count(a.signups-a.eligible14)+' recent signups excluded from conversion rates.';
   const trend=group(rows,'cohort_week').map(([w,r])=>[w,aggregate(r).signups]);const max=Math.max(1,...trend.map(([,n])=>n));
   $('trend-chart').innerHTML=trend.length?trend.map(([w,n])=>'<div class="trend-col"><div class="bar-area" title="'+esc(w)+': '+count(n)+' signups"><span class="bar-count">'+count(n)+'</span><div class="bar" style="height:'+(n/max*83)+'%"></div></div><span class="bar-label">'+esc(w.slice(5))+'</span></div>').join(''):'<p class="empty">No matching cohorts.</p>';
   const losses=[a.eligible14-a.kyc14,a.kyc14-a.activated14];
   $('insight').textContent=!a.eligible14?'No fully observed 14-day signup journeys for this selection. Broaden the cohort or wait for the observation window.':
    (losses[0]>=losses[1]?'Largest 14-day funnel loss: signup to KYC ('+count(losses[0])+' users). Investigate verification friction and completion reminders.':'Largest 14-day funnel loss: KYC to first successful payment ('+count(losses[1])+' users). Test onboarding to the first transaction.')+' Transaction success rate: '+pct(a.successful_txns,a.successful_txns+a.failed_txns)+'.';
   const cells=retentionCells(ret), weeks=Array.from({length:9},(_,i)=>i);
   $('heatmap').innerHTML=trend.length?'<table class="heat-table"><thead><tr><th scope="col">Cohort week</th>'+weeks.map(w=>'<th scope="col">W'+w+'</th>').join('')+'</tr></thead><tbody>'+trend.map(([w])=>'<tr><td>'+esc(w)+'</td>'+weeks.map(i=>{const c=cells.get(w+'|'+i);if(!c)return '<td class="no-data">—</td>';const r=c.active/c.eligible;const light=96-r*57;const label=pct(c.active,c.eligible)+' ('+count(c.active)+' / '+count(c.eligible)+' eligible)';return '<td tabindex="0" title="'+esc(label)+'" aria-label="'+esc(label)+'" style="background:hsl(170 47% '+light+'%);color:'+(r>.63?'#fff':'#143a39')+'">'+pct(c.active,c.eligible)+'</td>';}).join('')+'</tr>').join('')+'</tbody></table>':'<p class="empty">No matching cohorts.</p>';
   const segments=group(rows,'channel').map(([k,r])=>[k,aggregate(r)]);
   $('segment-table').innerHTML=segments.length?'<table class="segment-table"><thead><tr>'+['Channel','Signups','Eligible','KYC rate','Activation','Txn success','Volume'].map(v=>'<th scope="col">'+v+'</th>').join('')+'</tr></thead><tbody>'+segments.map(([k,x])=>'<tr><td>'+esc(k)+'</td><td>'+count(x.signups)+'</td><td>'+count(x.eligible14)+'</td><td>'+pct(x.kyc14,x.eligible14)+'</td><td>'+pct(x.activated14,x.eligible14)+'</td><td>'+pct(x.successful_txns,x.successful_txns+x.failed_txns)+'</td><td>'+money(x.volume_paise)+'</td></tr>').join('')+'</tbody></table>':'<p class="empty">No matching segments.</p>';
 }
 const violations=Object.values(meta.quality_violations).reduce((a,b)=>a+b,0);
 $('quality-status').textContent=violations?'Review required':'Passed · '+Object.keys(meta.quality_violations).length+' checks';
 $('quality-grid').innerHTML=[...Object.entries(meta.input_rows).map(([k,v])=>[k+' input rows',v]),...Object.entries(meta.quality_violations).map(([k,v])=>[k.replaceAll('_',' '),v])].map(([k,v])=>'<div class="quality-item"><strong>'+count(v)+'</strong>'+esc(k)+'</div>').join('');
 render();
}
