'use strict';
const $=id=>document.getElementById(id), val=id=>$(id).value.trim(), cents=id=>Math.round(Number(val(id))*100);
const fmt=n=>(n/100).toLocaleString('en-IN',{style:'currency',currency:'INR',minimumFractionDigits:n%100?2:0});
const dateLabel=d=>new Date(d+'T00:00:00Z').toLocaleDateString('en-IN',{day:'numeric',month:'short',timeZone:'UTC'});
const plus=(d,n)=>new Date(Date.parse(d)+86400000*n).toISOString().slice(0,10);
let state,selection='plan',pending,busy=false,approvedCSV='',family;
const raise=e=>{const m=$('message');m.textContent=e.message||e;m.hidden=false;for(const d of document.querySelectorAll('dialog[open]'))d.close()};
$('message').onclick=()=>$('message').hidden=true;
async function api(path,body){
 const r=await fetch('/api/v1/'+path,body?{method:'POST',headers:{'Content-Type':'application/json','X-Paisa':'1'},body:JSON.stringify(body)}:{cache:'no-store'});
 if(r.status===401){$('workspace').hidden=true;$('welcome').hidden=false}
 if(!r.ok)throw Error((await r.json()).detail||'Could not finish this action.');
 return r.json()
}
async function run(fn){
 if(busy)return;
 busy=true;$('message').hidden=true;
 try{await fn()}catch(e){raise(e)}finally{busy=false}
}
function node(tag,text){const n=document.createElement(tag);n.textContent=text;return n}
function button(text,fn){const b=node('button',text);b.type='button';b.onclick=fn;return b}
function row(box,...fields){const n=node('div','');n.className='row';for(const x of fields)n.append(typeof x==='string'?node('span',x):x);$(box).append(n)}
function clear(...ids){ids.forEach(id=>$(id).replaceChildren())}
function show(page){
 selection=page;window.pmCurrent?.('/studio?tab='+page);
 document.querySelectorAll('[data-page]').forEach(x=>x.hidden=x.dataset.page!==page);
 document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('on',x.dataset.tab===page));
 $('title').textContent=({plan:'Plan to payday',calendar:'Cash-flow calendar',inbox:'Activity & reminders',review:'Spending reports',circle:'Household'})[page];
 if(page==='circle'&&!busy)circle('read');
 window.scrollTo(0,0);
}
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>show(b.dataset.tab));
function action(op,data={},key='',next=selection){
 return run(async()=>{
  state=await api('actions',{op,data,key,version:state.version});
  document.querySelectorAll('dialog[open]').forEach(d=>d.close());
  if(op==='import'){$('sheet').value='';$('csv').value=''}
  if(op==='event')$('entry').reset();
  if(op==='rule')$('merchant').value='';
  draw();show(next)
 })
}
function series(){
 const p=state.projection;
 const points=p.rows.map(x=>x.close);
 const max=Math.max(...points,p.floor,1),min=Math.min(...points,p.floor,0),y=n=>145-128*(n-min)/(max-min);
 const path=points.map((n,i)=>(i?'L':'M')+(8+504*i/Math.max(points.length-1,1))+' '+y(n)).join(' ');
 $('chart').innerHTML='<svg viewBox="0 0 520 160" role="img" aria-label="Closing funds by date. Open Calendar for the complete table."><defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#ff954f" stop-opacity=".43"/><stop offset="1" stop-color="#ff934a" stop-opacity="0"/></linearGradient></defs><path d="'+path+' L512 155 H8 Z" fill="url(#g)"/><path d="M8 '+y(p.floor)+' H512" stroke="#ffedc9" stroke-dasharray="5 6"/><path d="'+path+'" stroke="#ff914d" stroke-width="3" fill="none"/>'+points.map((n,i)=>'<circle cx="'+(8+504*i/Math.max(points.length-1,1))+'" cy="'+y(n)+'" r="'+(points.length<26?4:2)+'" fill="#ffe5bf"><title>'+dateLabel(p.rows[i].date)+' · '+fmt(n)+'</title></circle>').join('')+'</svg>';
 $('legend').replaceChildren(node('span','Today'),node('span','Dashed line · '+fmt(p.floor)+' protected'),node('span',dateLabel(p.rows.at(-1).date)));
}
function compare(amount,date){
 const p=state.projection,rows=p.rows.filter(r=>r.date>=date);
 if(!rows.length||date<state.today)return null;
 const spare=Math.min(...rows.map(r=>r.low))-p.floor;
 return {cap:Math.max(0,spare),gap:spare-amount,prior:p.rows.some(r=>r.date<date&&r.low<p.floor),end:p.ending-amount}
}
function recalc(){
 clear('result','options');
 const v=cents('price'),p=state.projection,c=p&&compare(v,val('when'));
 $('result').className='';
 if(!c||!Number.isFinite(v)||v<1){$('result').textContent='Set funds and choose a price and date before payday.';return}
 $('slider').max=Math.max(10000,Math.ceil(v/100),Math.ceil(c.cap/100));
 $('slider').value=v/100;
 $('result').classList.toggle('warn',c.gap<0||c.prior);
 $('result').append(node('b',c.prior?'Earlier shortfall':fmt(Math.abs(c.gap))+(c.gap<0?' short of your reserve':' above your reserve')),node('div',fmt(c.end)+' before payday · '+fmt(c.cap)+' maximum on this date'));
 if(c.cap>0)$('options').append(button('Try '+fmt(c.cap),()=>{$('price').value=(c.cap/100).toFixed(2);recalc()}));
 $('options').append(button('Compare waiting',()=>{$('answer').textContent='Without this purchase, the closing balance would be '+fmt(p.ending)+'. The next pay cycle needs a new forecast.'}))
}
function draw(){
 const p=state.projection,b=state.plan;
 $('stamp').textContent=(state.name.startsWith('sample-')?'Fictional sample':state.name)+'   /   '+dateLabel(state.today)+' · IST';
 $('reset').hidden=!state.name.startsWith('sample-');
 $('workspace').hidden=false;
 $('payday').min=plus(state.today,1);$('payday').max=plus(state.today,90);
 $('edate').min=state.today;$('edate').value=state.today;
 $('when').min=state.today;
 if(!val('when')||val('when')<state.today||val('when')>=b.payday)$('when').value=state.today;
 clear('chart','legend','breakdown','days','events','saved','log','rows');
 if(!p){
    $('settings').textContent='Set up budget';
    $('days').append(node('p','Add opening funds and your payday to see the daily forecast.'),button('Set opening funds →',setup));
  }
  $('commit').hidden=true;
 $('answer').textContent='';
 const alerts=[];
 if(p){
  $('when').max=plus(b.payday,-1);
  $('ceiling').textContent=fmt(p.cap);
  $('summary').textContent=p.days+' days to payday · Lowest projected funds '+fmt(p.minimum)+' on '+dateLabel(p.lowDate);
  series();
  if(p.gap)alerts.push('Protected funds fall short by '+fmt(p.gap)+'.');
  const sum=k=>p.rows.reduce((a,x)=>a+x[k],0);
  const pendingIncome=b.events.filter(e=>e.kind==='pending'&&!e.paused).length;
  for(const [label,n] of [['Opening funds · '+dateLabel(b.start),b.opening],['Journal adjustment',-p.delta],['Upcoming bills',-sum('bills')],['Remaining essentials',-p.days*b.daily],['Upcoming income and refunds',sum('income')],['Buffer and goals',p.floor-p.held],['Active holds',p.held]])row('breakdown',label,node('b',fmt(n)));
  $('breakdown').append(node('p',pendingIncome+' pending income item(s) excluded. Forecast uses the lowest daily balance before credits.'));
  for(const d of p.rows)row('days',button(dateLabel(d.date),()=>location.assign('/discover?date='+d.date+'#ask')),d.labels.join(', ')||'Essentials',node('b',fmt(d.close)),node('small','Low '+fmt(d.low)));
 }else{
  $('ceiling').textContent='Start a plan';$('summary').textContent='Confirm your funds, daily essentials and payday to calculate the limit.';
  $('breakdown').append(button('Set opening funds',setup));
 }
 for(const e of b.events)row('events',e.name+' · '+fmt(e.amount)+' · '+e.kind+' · '+dateLabel(e.date)+' · '+e.repeat,...(e.kind==='bill'&&e.repeat==='once'&&!e.paused&&e.date>=state.today?[button('Record paid',()=>{if(confirm('Already paid '+fmt(e.amount)+' today? This adds one journal expense and removes the forecast bill. Skip if already logged.'))action('paid',{},e.id)})]:[]),button(e.paused?'Resume':'Pause',()=>action('pause',{},e.id)),button('Remove',()=>{if(confirm('Remove '+e.name+' from the forecast?'))action('remove',{},e.id)}));
 if(!b.events.length)$('events').textContent='No scheduled items.';
 for(const a of b.actions){
  const active=a.status==='approved',c=p&&compare(a.amount,a.date);
  const warning=active&&c&&(c.gap<0||c.prior);
  if(warning)alerts.push(a.name+' needs review. Current ceiling '+fmt(c.cap)+'.');
  if(active&&a.reminder&&a.reminder<=state.today)alerts.push('Reminder · '+a.name+' '+fmt(a.amount));
  row('saved',a.name+' · '+fmt(a.amount)+' · '+dateLabel(a.date)+' · '+a.status);
  if(a.status==='reserved')row('saved','Manage this hold in Decision centre');
  if(active){
   row('saved',warning?'Review budget':c?'Within forecast':'Outside forecast',button('Compare',()=>location.assign('/discover?comparison='+encodeURIComponent(a.id)+'#ask')),button('Tomorrow',()=>action('snooze',{},a.id)),button('Cancel',()=>action('cancel',{},a.id)))
  }
 }
 if(!b.actions.length)$('saved').textContent='Approved comparisons appear here.';
 else $('saved').append(button('Clear expired and cancelled',()=>action('clear')));
 for(const l of b.log)row('log',l.label,node('small',l.at));
 if(!b.log.length)$('log').textContent='No changes yet.';
 $('banner').hidden=!alerts.length;$('banner').textContent=alerts.join(' ');
 recalc();reports()
}
function setup(){
 const b=state.plan;
 for(const id of ['opening','daily','buffer'])$(id).value=b[id]==null?'':b[id]/100;
 $('payday').value=state.projection?b.payday:plus(state.today,10);
 $('modal').showModal()
}
$('settings').onclick=setup;
document.querySelector('.close').onclick=()=>$('modal').close();
$('setup').onsubmit=e=>{e.preventDefault();action('base',{opening:cents('opening'),daily:cents('daily'),buffer:cents('buffer'),payday:val('payday')})};
$('reset').onclick=()=>{if(confirm('Reset the sample forecast, rules and comparisons? The journal stays unchanged.'))action('reset',{},'','plan')};
$('entry').onsubmit=e=>{e.preventDefault();action('event',{name:val('ename'),kind:val('kind'),amount:cents('amt'),date:val('edate'),repeat:val('repeat')})};
$('kind').onchange=()=>{
 const goal=val('kind')==='goal';
 if(goal)$('repeat').value='once';
 $('repeat').disabled=goal;
 $('eventHelp').textContent=goal?'This full amount is protected immediately, regardless of deadline.':'Exclude expenses already covered by your daily allowance.'
};
$('price').oninput=$('when').onchange=recalc;
$('slider').oninput=()=>{$('price').value=val('slider');recalc()};
$('scenario').onsubmit=e=>{
 e.preventDefault();
 run(async()=>{
  const data={name:val('purchase'),amount:cents('price'),date:val('when'),remind:$('remind').checked};
  const r=await api('actions',{op:'preview',data,version:state.version});
  pending={data,key:r.key};
  $('details').replaceChildren(node('h2',data.name+' · '+fmt(data.amount)),node('p',dateLabel(data.date)+' · '+(data.remind?'In-app reminder on this date':'No reminder')),node('p',r.prior||r.difference<0?'Not enough headroom. Edit the price or your budget.':'Save this comparison only. No expense or payment will be created. Review expires in 10 minutes.'));
  $('apply').hidden=r.prior||r.difference<0;
  $('confirm').showModal()
 })
};
$('apply').onclick=()=>action('approve',pending.data,pending.key,'inbox');
$('discard').onclick=()=>action('reject');
$('query').onsubmit=e=>{
 e.preventDefault();
 const q=val('question').toLowerCase().replace(/,/g,'').replace(/[౦-౯०-९]/g,n=>String(n.charCodeAt(0)-(n>='౦'?3174:2406))).replace(/రేపు|कल/g,'tomorrow').replace(/ఈరోజు|ఈ రోజు|आज/g,'today'),amount=q.match(/\d+(?:\.\d{1,2})?/g);
 if(/-\s*\d|\d+\.\d{3}/.test(q)||amount?.length>1){$('answer').textContent='I found multiple numbers. Enter a single price and date below.';return}
 if(amount)$('price').value=amount[0];
 const days=['sunday','monday','tuesday','wednesday','thursday','friday','saturday'];
 let d=state.today,idx=days.findIndex((x,i)=>[x,['ఆదివారం','సోమవారం','మంగళవారం','బుధవారం','గురువారం','శుక్రవారం','శనివారం'][i],['रविवार','सोमवार','मंगलवार','बुधवार','गुरुवार','शुक्रवार','शनिवार'][i]].some(w=>q.includes(w)));
 if(idx>=0)d=plus(d,(7+idx-new Date(d).getUTCDay())%7);
 else if(q.includes('tomorrow'))d=plus(d,1);
 else if(!q.includes('today'))d=val('when');
 if(/వారాంత|weekend|सप्ताहांत/.test(q)){$('answer').textContent='Choose the exact weekend date below.';recalc();return}
 if(!amount&&idx<0&&!/today|tomorrow/.test(q)){$('answer').textContent='Try “Can I spend 5000?” or “What about Friday?”';return}
 $('when').value=d;recalc();
 $('answer').textContent='Comparing '+fmt(cents('price'))+' on '+dateLabel(d)+'. Check the fields before approval.'
};
let recorder;
$('dictate').onclick=async()=>{
 if(recorder?.state==='recording'){recorder.stop();return}
 if(!confirm('Send up to 15 seconds of audio to Sarvam? Credits may be used.'))return;
 let stream;
 try{
  stream=await navigator.mediaDevices.getUserMedia({audio:true});
  const rec=new MediaRecorder(stream);recorder=rec;
  const chunks=[];
  rec.ondataavailable=e=>chunks.push(e.data);
  rec.onstop=async()=>{
   stream.getTracks().forEach(x=>x.stop());$('dictate').textContent='Record';
   try{
    const body=new FormData();body.append('file',new Blob(chunks,{type:rec.mimeType}),'voice.webm');body.append('language',val('speech'));
    const r=await fetch('/transcribe',{method:'POST',body});const result=await r.json();
    if(!r.ok)throw Error(result.detail);
    $('question').value=result.text;$('answer').textContent='Review your transcript and select Use question.'
   }catch(e){raise(e)}
  };
  rec.start();$('dictate').textContent='Stop recording';
  setTimeout(()=>{if(rec.state==='recording')rec.stop()},15000)
 }catch(e){stream?.getTracks().forEach(x=>x.stop());raise(e)}
};
function reports(){
 const i=state.insights;
 clear('weeks','signals','rules','category');
 for(const c of state.categories){
  $('category').add(new Option(c,c));
  const n=i.week[c]||0,d=n-(i.previous[c]||0);
  row('weeks',c,node('b',fmt(n)),node('span',(d>0?'+':'')+fmt(d)+' vs prior week'))
 }
 $('weeks').append(node('p','Seven days ending today compared with the previous seven. Missing days count as zero.'));
 for(const r of i.recurring)row('signals','Possible recurring · '+r.name+' · '+fmt(r.amount));
 for(const r of i.duplicates)row('signals','Check '+r.count+' entries · '+r.name+' · '+fmt(r.amount)+' · '+r.date);
 if(!$('signals').children.length)$('signals').textContent='No matching patterns found.';
 for(const [name,c] of Object.entries(state.plan.rules))row('rules',name,c);
 $('undo').hidden=state.plan.batchVersion!==state.version;
 $('sessions').textContent=state.sessions+' active session(s).';
 $('month').value=state.today.slice(0,7);statement()
}
function statement(){
 const items=state.items.filter(x=>x.day.startsWith(val('month')));
 clear('report');
 $('report').append(node('h2','PaisaMitra · '+val('month')),node('p','Confirmed expenses in IST · '+items.length+' entries · '+fmt(items.reduce((a,x)=>a+Math.round(Number(x.amount)*100),0))));
 for(const x of items)row('report',x.day,x.label,x.category,node('b','₹'+x.amount))
}
$('month').onchange=statement;
$('print').onclick=()=>window.print();
$('revoke').onclick=()=>action('revoke');
$('rule').onsubmit=e=>{e.preventDefault();action('rule',{name:val('merchant'),category:val('category')})};
$('sheet').oninput=()=>{clear('rows');$('commit').hidden=true};
$('csv').onchange=async()=>{
 const f=$('csv').files[0];if(!f)return;
 if(f.size>120000)return raise('Choose a CSV under 120 KB.');
 $('sheet').value=await f.text();$('sheet').oninput()
};
$('check').onclick=()=>run(async()=>{
 const text=val('sheet'),items=await api('preview-import',{text});
 if(text!==val('sheet'))return;
 approvedCSV=text;clear('rows');
 for(const x of items)row('rows',x.day+' · '+x.label+' · '+x.category,fmt(x.amount),x.skip?'Skip duplicate':'New');
 $('commit').hidden=!items.some(x=>!x.skip)
});
$('commit').onclick=()=>{if(approvedCSV===val('sheet'))action('import',{text:approvedCSV})};
$('undo').onclick=()=>action('undo');
function circle(op,data={}){
 return run(async()=>{
  family=await api('circle',{op,...data});
  clear('members','family');
  $('familyTitle').textContent=family.title||'Shared household';
  if(!family.title){
   $('family').append(node('p','Create a private space or join someone using a one-time invite. Use regular accounts for sharing.'));
   $('members').innerHTML='<input id="familyName" placeholder="Household name" aria-label="Household name"><button id="create">Create space</button><hr><input id="ticket" placeholder="Invitation code" aria-label="Invitation code"><button id="join">Join</button>';
   $('create').onclick=()=>circle('create',{label:val('familyName')});
   $('join').onclick=()=>circle('join',{key:val('ticket')});
   return
  }
  const owner=family.role==='owner';
  if(owner){
   $('members').innerHTML='<select id="role" aria-label="Invite role"><option value="viewer">Viewer</option><option value="editor">Editor</option></select><button id="invite">Issue one-time code</button>';
   $('invite').onclick=()=>circle('invite',{role:val('role')});
   if(family.code)$('members').append(node('p','Private invite · expires in one hour · replaces previous code'),node('code',family.code))
  }
  for(const m of family.members){
   row('members',m.name,m.role,...(owner&&m.role!=='owner'?[button('Remove',()=>{if(confirm('Remove member access?'))circle('kick',{number:m.member})})]:[]))
  }
  $('members').append(button(owner?'Delete shared space':'Leave space',()=>{if(confirm(owner?'Delete all shared entries and memberships?':'Leave this space? Shared entries remain.'))circle('leave')}));
  const sum=k=>family.entries.reduce((a,x)=>x.kind===k?a+x.amount:a,0);
  row('family','Shared targets',fmt(sum('target')));
  row('family','Contributions',fmt(sum('contribution')));
  row('family','Expenses',fmt(sum('expense')));
  row('family','Equal shares','Based on membership when posted');
  if(family.role!=='viewer'){
   const f=node('form','');
   f.innerHTML='<input aria-label="Shared label" required id="sharedLabel" placeholder="Shared purchase or goal"><input type="number" min=".01" step=".01" id="sharedAmount" required aria-label="Amount in rupees" placeholder="₹"><select id="sharedKind" aria-label="Shared entry type"><option value="expense">Expense</option><option value="target">Target</option><option value="contribution">Contribution</option></select><button class="primary">Share with members</button>';
   $('family').append(f);
   f.onsubmit=e=>{e.preventDefault();circle('post',{label:val('sharedLabel'),amount:cents('sharedAmount'),kind:val('sharedKind')})}
  }
  for(const x of family.entries){
   const name=family.members.find(m=>m.member===x.author)?.name||'Former member';
   row('family',x.label+' · '+x.kind+' · '+name,fmt(x.amount)+(x.kind==='expense'?(x.headcount?' · '+fmt(Math.round(x.amount/x.headcount))+' each / '+x.headcount:' · Historical split unknown'):''),...(owner||family.me===x.author&&family.role==='editor'?[button('Remove',()=>{if(confirm('Remove this shared entry?'))circle('remove',{number:x.id})})]:[]))
  }
 })
}
run(async()=>{state=await api('forecast');draw();const page=new URLSearchParams(location.search).get('tab');show(['calendar','inbox','review','circle'].includes(page)?page:'plan')}).then(()=>{if(location.search.includes('setup=1')&&state)setup();if(selection==='circle'&&!family)circle('read')});
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
