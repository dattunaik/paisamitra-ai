'use strict';
const $=id=>document.getElementById(id), val=id=>$(id).value.trim(), money=p=>'₹'+(p/100).toLocaleString('en-IN',{maximumFractionDigits:2});
let s,profiles,preview,busy=false,seq=0;
function msg(m){$('notice').hidden=!m;$('notice').textContent=m}
$('notice').onclick=()=>msg('');
async function api(path,body,extra={}){
 const r=await fetch(path,{method:body?'POST':'GET',headers:{'Content-Type':'application/json','X-Paisa':'1',...extra},body:body?JSON.stringify(body):undefined,cache:'no-store'});
 const j=await r.json();if(!r.ok)throw Error(j.detail||'Request failed');return j
}
async function run(f){if(busy)return;busy=true;msg('');try{await f()}catch(e){msg(e.message)}finally{busy=false}}
function line(parent,text){const d=document.createElement('div');d.className='line';d.textContent=text;$(parent).append(d);return d}
function btn(parent,label,fn){const b=document.createElement('button');b.type='button';b.textContent=label;b.onclick=fn;parent.append(b)}
function theme(dark){document.body.classList.toggle('dark',dark);$('theme').textContent=dark?'Light':'Dark'}
theme(localStorage.pmTheme==='dark');
$('theme').onclick=()=>{localStorage.pmTheme=document.body.classList.contains('dark')?'light':'dark';theme(localStorage.pmTheme==='dark')};
function dialog(h,t,label,fn){
 $('heading').textContent=h;$('explain').textContent=t;$('next').textContent=label;
 $('next').onclick=()=>{$('modal').close();fn()};$('back').onclick=()=>$('modal').close();$('modal').showModal()
}
function act(op,data={},key=''){return api('/api/v1/actions',{op,version:s.version,data,key})}
function change(op,data,key){run(async()=>{s=await act(op,data,key);draw();msg('Saved. Your forecast has been recalculated.')})}
function graph(p){
 const values=p.rows.map(r=>r.close),lo=Math.min(0,p.floor,...values),hi=Math.max(1,p.floor,...values);
 const y=n=>151-(n-lo)*139/(hi-lo), pts=values.map((v,i)=>[6+498*i/Math.max(1,values.length-1),y(v)]);
 const path='M'+pts.map(x=>x.join(' ')).join(' L');
 $('graph').innerHTML='<svg viewBox="0 0 510 162" role="img" aria-label="Projected closing cash, dashed protected floor"><defs><linearGradient id="gold" x2="0" y2="1"><stop stop-color="#ff9044" stop-opacity=".42"/><stop offset="1" stop-color="#ff9044" stop-opacity="0"/></linearGradient></defs><path d="'+path+' L504 160 L6 160Z" fill="url(#gold)"/><path d="M6 '+y(p.floor)+' H504" stroke="#fff2cf" stroke-dasharray="5 6"/><path d="'+path+'" fill="none" stroke="#ff984f" stroke-width="3"/>'+pts.map(([x,v])=>'<circle cx="'+x+'" cy="'+v+'" r="3.5" fill="#ffdfb4"/>').join('')+'</svg>'
}
function price(){return Math.round(Number(val('price'))*100)}
function compare(){
 const a=price(),p=s.projection,date=val('when'),rows=p.rows.filter(x=>x.date>=date);
 const valid=a>0&&a<=9999999999&&date>=s.today&&date<s.plan.payday&&Number.isSafeInteger(a);
 const prior=p.rows.some(x=>x.date<date&&x.low<p.floor);
 const room=rows.length?Math.min(...rows.map(x=>x.low))-p.floor:0;
 const diff=room-a;
 $('reserve').disabled=!valid||a>p.cap;
 $('saveIdea').disabled=!valid||prior||diff<0;
 $('reserve').textContent=a>p.cap&&diff>=0?'Future funds only · compare below':'Review reservation →';
 $('verdict').classList.toggle('short',prior||diff<0);
 $('verdict').textContent=!valid?'Choose a positive price and a date before payday.':prior?'Earlier shortfall · check your calendar.':diff<0?'Not yet · '+money(-diff)+' short of protected funds.':(diff<p.days*s.plan.daily*.1||diff===0?'Tight':'Fits')+' · '+money(diff)+' left above protected funds on this plan.';
 $('choices').replaceChildren();
 if(room>0&&a!==room)btn($('choices'),'Try '+money(room),()=>{$('price').value=room/100;compare()});
 btn($('choices'),'Wait',()=>{$('verdict').textContent='Without this purchase, projected cash before payday is '+money(p.ending)+'. Reconfirm funds next cycle.'});
 if(valid)sessionStorage.setItem('pmDraft',JSON.stringify({version:s.version,item:val('item'),date,a}));
}
function stats(){
 const p=s.projection,items=s.items,total=key=>items.filter(x=>x.day.startsWith(key)).reduce((a,x)=>a+Math.round(Number(x.amount)*100),0);
 $('figures').replaceChildren();
 for(const [name,n,desc,url] of [['Daily spend',total(s.today),'Recorded today','/app?view=journal'],['Month to date',total(s.today.slice(0,7)),'View spending trends','/app'],['Upcoming bills',p.rows.reduce((a,x)=>a+x.bills,0),'Before payday','/studio?tab=calendar'],['Protected funds',p.floor,'Goals, buffer & holds','/studio?tab=plan']]){
  const a=document.createElement('a');a.href=url;
  a.innerHTML='<small>'+name+'</small><b>'+money(n)+'</b><span>'+desc+' ↗</span>';$('figures').append(a);
 }
}
function timeline(){
 const r=preview.rows[Number(val('day'))];
 $('timeline').textContent=r.date+' · Low '+money(r.low)+' · Close '+money(r.close)+' · '+(r.labels.join(', ')||'Daily essentials');
}
function simulation(p){
 preview=p;$('day').max=p.days-1;$('day').value=p.days-1;timeline();
 $('shock').textContent='Lowest funds '+money(p.minimum)+' on '+p.lowDate+'. '+(p.gap?'Protected amount short by '+money(p.gap):'Room for purchases '+money(p.cap))+'.';
}
function allocation(){
 const p=s.projection,income=Math.round(Number(val('salary'))*100),saving=Math.round(income*Number(val('rate'))/100),cost=p.rows.reduce((n,r)=>n+r.bills+s.plan.daily,0);
 $('percent').textContent=val('rate')+'%';
 $('allocation').textContent='Commitments and essentials '+money(cost)+' · Savings '+money(saving)+' · Remainder '+money(income-cost-saving);
}
function draw(){
 const p=s.projection,b=s.plan,f=profiles[b.profile],sample=s.name.startsWith('sample-');
 $('identity').textContent=(sample?'Fictional sample · '+(f?.role||'Preview'):'Local account')+' / '+s.today+' IST';
 $('hello').textContent='Hello, '+(f?.name||s.name)+'.';
 $('exit').hidden=false;$('exit').textContent=sample?'Switch demo':'Sign out';
 $('empty').hidden=!!p;$('ready').hidden=!p;$('tour').hidden=!p;onboarding();if(!p)return;
 $('cap').textContent=money(p.cap);
 if(b.start!==s.today)msg('Forecast based on older funds. Confirm your balance in Budget setup before relying on it.');$('summary').textContent=(p.gap?money(p.gap)+' short of your floor · ':'')+p.days+' days to payday · Low point on '+p.lowDate;
 $('end').textContent=p.rows.at(-1).date+' · Dashed line protects '+money(p.floor);
 $('holds').textContent=money(p.held);$('floor').textContent=money(p.floor-p.held);$('low').textContent=money(p.minimum);
 $('stamp').textContent='Opening funds confirmed '+b.start+'. Recheck after historical edits or missed entries.';
 $('conversation').replaceChildren();$('when').min=s.today;$('when').max=p.rows.at(-1).date;
 if(!val('when')||val('when')<s.today||val('when')>=$('when').max&&val('when')!==$('when').max)$('when').value=s.today;
 stats();graph(p);compare();seq++;$('lag').value=0;$('lagLabel').textContent='On time';simulation(p);allocation();
 $('list').replaceChildren();$('matches').replaceChildren();
 for(const a of b.actions.filter(x=>x.status==='reserved')){
  const n=line('list',a.name+' · '+money(a.amount));n.append(document.createElement('br'));
  btn(n,'Record spent',()=>dialog('Record once?',a.name+' · '+money(a.amount)+' will be logged today and the hold closed. If already logged, release instead.','Record expense',()=>change('settle',{},a.id)));
  btn(n,'Release',()=>dialog('Release this hold?',a.name+' · '+money(a.amount)+' will become available again.','Release',()=>change('release',{},a.id)))
 }
 if(!$('list').children.length)line('list','No active holds. Reserve a purchase after review.');
 $('bill').hidden=!sample||b.events.some(e=>e.name==='Electricity');
 for(const e of b.events.filter(x=>x.kind==='bill'&&x.repeat==='once'&&!x.paused)){
  const a=s.items.find(x=>x.label.toLowerCase()===e.name.toLowerCase()&&x.day===e.date&&Math.round(x.amount*100)===e.amount&&!b.matched?.includes(x.id));
  if(a)btn($('matches'),'Match '+e.name,()=>dialog('Already recorded?',e.date+' · '+money(e.amount)+' matches journal row '+a.id+'. Remove this forecast bill without recording another expense?','Match',()=>change('match',{id:a.id},e.id)))
 }
 const i=s.insights;
 $('review').replaceChildren();
 for(const [cat,n] of Object.entries(i.week).sort((a,b)=>b[1]-a[1]).slice(0,3)){
  const d=n-(i.previous[cat]||0);line('review',cat+' · '+money(n)+' · '+money(Math.abs(d))+(d>0?' more':d<0?' less':' change')+' vs previous week')
 }
 line('review',i.recurring.length+' possible recurring charges · '+i.duplicates.length+' duplicate groups. Open Reports to inspect.');
}
function home(){
 $('exit').onclick=()=>run(async()=>{await api('/journal/logout',{});location.reload()});
 $('price').oninput=$('item').oninput=$('when').onchange=compare;$('day').oninput=timeline;$('rate').oninput=$('salary').oninput=allocation;
 $('lag').oninput=async()=>{
  const n=++seq,d=val('lag');$('lagLabel').textContent=d+' extra days';
  try{const p=await api('/api/v3/delay?days='+d);if(seq===n)simulation(p)}catch(e){msg(e.message)}
 };
 function propose(save){
  if(!$('proposal').reportValidity())return;
  run(async()=>{
   const data={name:val('item'),date:val('when'),amount:price(),remind:save};
   const r=await act('preview',data);
   if(r.difference<0||r.prior||(!save&&data.amount>s.projection.cap))throw Error('Refresh the plan and try again.');
   dialog(save?'Save comparison?':'Reserve '+money(data.amount)+'?',data.name+' · '+money(data.amount)+' · '+data.date+'. '+(save?'Save an in-app reminder only. Your available funds stay unchanged.':'Today’s available amount falls to '+money(s.projection.cap-data.amount)+'. Hold until recorded or released. No money moves.'),save?'Save reminder':'Confirm hold',()=>change(save?'approve':'reserve',data,r.key))
  })
 }
 $('proposal').onsubmit=e=>{e.preventDefault();propose(false)};
 $('saveIdea').onclick=()=>propose(true);
 $('bill').onclick=()=>change('event',{name:'Electricity',amount:60000,date:s.today,kind:'bill'});
 $('feedback').onsubmit=e=>{e.preventDefault();run(async()=>{await api('/api/v3/rating',{stars:+val('stars'),reason:val('reason')});msg('Thanks. Your rating was saved locally.')})};
 $('speak').onclick=()=>{
 if(!window.speechSynthesis)return msg('Speech unavailable. Read the summary above.');
 if(!confirm('Read the figures using your browser speech service? Your browser may use an online voice.'))return;
 speechSynthesis.cancel();const u=new SpeechSynthesisUtterance('Your plan shows '+s.projection.cap/100+' rupees available to reserve. '+$('summary').textContent+'. '+$('review').innerText);u.lang='en-IN';speechSynthesis.speak(u)
 };
 $('stop').onclick=()=>window.speechSynthesis?.cancel();
 $('tour').onclick=()=>{
 const steps=[['cash','Start with the low point','The orange line shows closing cash. The dashed line protects the buffer, goals and active holds.'],['ask','Check before spending','Try a smaller amount. A confirmed hold reduces the next purchase ceiling.'],['commit','Change the plan','A new bill can affect a decision. Record spent once, or release an unused hold.'],['time','Stress-test payday','Drag the slider to see how extra days affect headroom without changing the actual plan.']];
 function step(i){if(!steps[i])return;const [id,h,t]=steps[i];$(id).scrollIntoView({block:'center'});dialog(h,t,i===3?'Finish':'Next',()=>step(i+1))}step(0)
 };
 run(async()=>{
  profiles=await api('/api/v3/profiles');
  if(!(await api('/journal')).name){
   $('guest').hidden=false;
   profiles.forEach((f,i)=>{
    const n=document.createElement('div');n.className='col-md-6 col-lg-4';
    n.innerHTML='<section class="h-100"><small>'+f.role+'</small><h2>'+f.name+'</h2><p>'+money(f.income*100)+' monthly illustration<br>'+f.idea+' · '+money(f.price*100)+'</p></section>';
    btn(n.firstChild,'Open sample →',()=>run(async()=>{await api('/journal/sample?profile='+i,{});location.reload()}));$('profiles').append(n)
   });return
  }
  s=await api('/api/v1/forecast');const f=profiles[s.plan.profile];
  $('salary').value=f?.income||'';$('price').value=f?.price||'';$('item').value=f?.idea||'Purchase';
  const query=new URLSearchParams(location.search);
  const draft=JSON.parse(sessionStorage.getItem('pmDraft')||'null');
  if(draft?.version===s.version){$('item').value=draft.item;$('price').value=draft.a/100;$('when').value=draft.date}
  const saved=s.plan.actions.find(x=>x.id===query.get('comparison'));
  if(saved){$('item').value=saved.name;$('price').value=saved.amount/100;$('when').value=saved.date}
  if(query.has('date'))$('when').value=query.get('date');
  $('member').hidden=false;draw();
  if(['#ask','#assistant'].includes(location.hash))$(location.hash.slice(1)).scrollIntoView()
 })
}
if($('member'))home();
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
