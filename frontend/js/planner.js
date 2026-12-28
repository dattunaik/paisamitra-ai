let pendingGoal=null, reserveNow=0;
const calculatePlan=(goal,approve=false)=>journal('/planner',{goal,approve,version:book.version});
function present(plan,draft){
  const box=el('advice'),g=plan.goal;
  box.replaceChildren();
  el('use').hidden=!g||plan.days<=0||g.saved===g.target;
  el('approve').hidden=!draft;
  el('delta').textContent='Last seven days: '+inr(plan.week)+' · Previous seven: '+inr(plan.previous)+
    (plan.duplicates?' · '+plan.duplicates+' possible duplicate(s). Check Expenses.':'');
  if(!g){box.append(node('p','Enter a target to see your daily reserve and a breakdown of possible spending changes.'));return}
  reserveNow=plan.reserve;
  box.append(node('h2',g.title));
  const bar=document.createElement('progress');
  bar.max=g.target;bar.value=g.saved;bar.setAttribute('aria-label','Goal progress');
  box.append(bar,node('p',inr(g.saved)+' of '+inr(g.target)+' saved'));
  if(g.target===g.saved){box.append(node('h2','Goal reached'));return}
  if(plan.days<=0){box.append(node('p','The deadline has passed. Choose a new date.'));return}
  box.append(node('strong',inr(plan.reserve)+' / day'),node('p',plan.days+' days left · '+(plan.short?
    'Today’s budget falls short by '+inr(plan.short)+'. Consider a longer timeline.':
    inr(plan.spend)+' available to spend today after the reserve.')));
  if(plan.suggestions.length){
    box.append(node('h2','One possible adjustment'),node('p','For the next '+Math.min(7,plan.days)+' days, try reducing these categories by up to 20% of last week’s spend.'));
    for(const x of plan.suggestions)box.append(node('p',x.category+' · Cut '+inr(x.reduction)+' from '+inr(x.baseline)));
  }
  if(plan.uncovered)box.append(node('p',inr(plan.uncovered)+' of this period’s target would need another source.'));
}
async function loadPlan(){
  const plan=await calculatePlan(null),g=plan.goal;
  el('trial').hidden=!plan.trial;
  el('danger').hidden=plan.trial;
  el('newLimit').value=book.limit;
  el('deadline').min=book.date;
  el('deadline').value=g?.due||new Date(Date.parse(book.date)+9*86400000).toISOString().slice(0,10);
  el('erase').hidden=!g;
  if(g){
    el('purpose').value=g.title;
    el('target4').value=(g.target/100).toFixed(2);
    el('bank4').value=(g.saved/100).toFixed(2);
    el('brief').hidden=false;
    el('brief').textContent=g.title+'  ·  '+(g.saved===g.target?'Goal reached':plan.days>0?'Set aside '+inr(plan.reserve)+' today':'Review deadline')+'  →';
  }
  present(plan,false);
}
el('builder').oninput=()=>{
  pendingGoal=null;
  el('approve').hidden=el('use').hidden=true;
  el('advice').textContent='Build your plan to review the new numbers.';
};
el('builder').onsubmit=e=>{
  e.preventDefault();
  const goal={title:el('purpose').value,target:el('target4').value,saved:el('bank4').value,due:el('deadline').value};
  run(async()=>{
    const result=await calculatePlan(goal);
    pendingGoal=goal;
    present(result,true);
    el('proposal').scrollIntoView({block:'nearest'});
  });
};
el('approve').onclick=()=>{if(pendingGoal)run(async()=>{await calculatePlan(pendingGoal,true);location.replace('/app')})};
el('erase').onclick=()=>{if(confirm('Remove this saved goal? Your expenses stay unchanged.'))run(async()=>{await calculatePlan(null,true);location.replace('/app')})};
el('use').onclick=()=>{
  switchView('planning');
  el('reserve').value=(reserveNow/100).toFixed(2);
  el('projection').textContent='';
  el('goalInfo').textContent='';
  el('price').focus();
};
el('manual').onclick=()=>{
  if(rows.children.length>=15){statusBox.textContent='Review up to 15 rows at once.';return}
  const entries=Array.from(rows.children,line=>{
    const [label,amount]=line.querySelectorAll('input');
    return {label:label.value,rupees:amount.value,day:line.querySelector('select').value};
  });
  show([...entries,{label:'',day:'today'}]);
  rows.lastElementChild.querySelector('input').focus();
};
el('setLimit').onsubmit=e=>{
  e.preventDefault();
  if(confirm('Update the daily limit? Unsaved drafts will clear.'))change('/confirm',{version:book.version,limit:el('newLimit').value});
};
el('closeAccount').onsubmit=e=>{
  e.preventDefault();
  if(!confirm('Permanently delete your account and expenses?'))return;
  const password=el('confirmPass').value;
  el('confirmPass').value='';
  run(async()=>{await journal('/close',{version:book.version,password});location.replace('/')});
};
new MutationObserver(()=>{
  if(!el('projection').textContent)el('alternatives').hidden=true;
}).observe(el('projection'),{childList:true});
function comparePurchase(result){
  const max=Number(result.cap),gap=Number(result.shortfall);
  el('alternatives').hidden=true;
  if(gap<=0||max<=0)return;
  el('optionText').textContent='Reduce this purchase by ₹'+result.shortfall+' to protect the reserve.';
  el('retryPrice').textContent='Try ₹'+result.cap+' instead';
  el('retryPrice').onclick=()=>{
    el('price').value=result.cap;
    el('scenario').requestSubmit();
  };
  el('alternatives').hidden=false;
}
