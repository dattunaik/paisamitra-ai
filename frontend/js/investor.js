'use strict';
const fourKinds=['Account','Monthly income','Goal','Debt','Monthly limit','Subscription'];
const fourLabels=['Accounts','Income','Goals','Debts & EMIs','Budgets','Subscriptions'];
function node4(tag,txt,cls){
 const el=document.createElement(tag);el.textContent=txt;if(cls)el.className=cls;return el
}
async function portfolio(){
 $('print4').onclick=()=>window.print();
 const records=await api('/api/v4/records');
 const sum=(kind,key='amount')=>records.filter(x=>x.kind===kind).reduce((n,x)=>n+x[key],0);
 const month=s.today.slice(0,7), expenses=s.items.filter(x=>x.day.startsWith(month));
 const spent=items=>items.reduce((n,x)=>n+Math.round(Number(x.amount)*100),0);
 const income=sum('Monthly income'), emi=sum('Debt','progress'), fixed=emi+sum('Subscription');
 const stats=$('fourStats');stats.replaceChildren();
 for(const [title,v] of [['Account balances',sum('Account')],['Monthly income',income],['Month spent',spent(expenses)],['EMIs & subscriptions',fixed]]){
  const box=node4('section','');box.append(node4('small',title),node4('h2',money(v)));stats.append(box)
 }
 const alerts=$('signals');alerts.replaceChildren();
 for(const x of records.filter(r=>r.kind==='Monthly limit')){
  const used=spent(expenses.filter(e=>e.category===x.name));
  alerts.append(node4('p',x.name+' · '+money(used)+' of '+money(x.amount)+(used>x.amount?' · Over by '+money(used-x.amount):' · '+money(x.amount-used)+' left')))
 }
 if(!alerts.children.length)alerts.append(node4('p','Choose Budgets to set monthly spending limits by category.'));
 const history=$('history4');history.replaceChildren();
 const series=Array.from({length:6},(_,i)=>{
  const date=new Date(month+'-01');date.setUTCMonth(date.getUTCMonth()-5+i);
  return [date.toLocaleString('en-IN',{month:'short',timeZone:'UTC'}),spent(s.items.filter(x=>x.day.startsWith(date.toISOString().slice(0,7))))]
 });
 for(const [label,v] of series){
  const bar=node4('progress','');bar.max=Math.max(1,...series.map(r=>r[1]));bar.value=v;bar.setAttribute('aria-label',label);
  const row=node4('div','','historyRow');row.append(node4('span',label),bar,node4('b',money(v)));history.append(row)
 }
 $('health4').textContent=income?'EMIs and subscriptions represent '+(100*fixed/income).toFixed(1)+'% of recorded monthly income.':'Add monthly income to compare fixed costs.';
 const kind=$('kind4'),form=$('form4');
 if(!kind.options.length)fourKinds.forEach((k,i)=>kind.add(new Option(fourLabels[i],k)));
 function render(){
  const k=kind.value,limit=k==='Monthly limit';
  $('name4').hidden=limit;$('name4').required=!limit;$('cat4').hidden=!limit;
  $('extra4').hidden=!['Debt','Goal'].includes(k);
  $('extraLabel').textContent=k==='Debt'?'Monthly EMI (₹)':'Already saved (₹)';
  $('amtLabel').textContent=({'Account':'Current balance','Debt':'Outstanding amount','Goal':'Target','Monthly limit':'Category limit'})[k]||'Monthly amount';
  $('rows4').replaceChildren();$('recordTitle').textContent=kind.selectedOptions[0].text;
  for(const r of records.filter(x=>x.kind===k)){
   const row=node4('div','','recordRow'),desc=node4('div','');
   desc.append(node4('b',r.name),node4('div',money(r.amount)+(k==='Debt'?' · EMI '+money(r.progress):k==='Goal'?' · Saved '+money(r.progress):'')));
   if(k==='Goal'){const g=node4('progress','');g.max=r.amount;g.value=r.progress;g.setAttribute('aria-label',r.name);desc.append(g)}
   row.append(desc);
   btn(row,'Edit',()=>{if(limit)$('cat4').value=r.name;else $('name4').value=r.name;$('amt4').value=r.amount/100;$('extraValue').value=r.progress/100;$('amt4').focus()});
   btn(row,'Remove',()=>{if(confirm('Remove '+r.name+' from your records?'))run(async()=>{await api('/api/v4/remove/'+r.id,{});await portfolio()})});
   $('rows4').append(row)
  }
  if(!$('rows4').children.length)$('rows4').append(node4('p','Add your first entry using the form.'));
 }
 if(!$('cat4').options.length)s.categories.forEach(c=>$('cat4').add(new Option(c,c)));
 function clear(){for(const id of ['name4','amt4','extraValue'])$(id).value=''}
 kind.onchange=()=>{clear();render()};render();
 form.onsubmit=e=>{
  e.preventDefault();
  const name=val(kind.value==='Monthly limit'?'cat4':'name4'), amount=Math.round(Number(val('amt4'))*100);
  if(!name||!confirm('Save '+name+' at '+money(amount)+'? This replaces an entry with the same name in this group.'))return;
  run(async()=>{await api('/api/v4/records',{kind:kind.value,name,amount,progress:$('extra4').hidden?0:Math.round(Number(val('extraValue'))*100)});clear();await portfolio()})
 };
}
