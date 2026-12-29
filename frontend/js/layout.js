const titles={goals:'Savings goals',overview:'Spending overview',journal:'Expenses',coach:'Voice Coach',planning:'Planning',capture:'Add expenses'};
function switchView(name){
  const guest=!book.name;
  if(!guest)window.pmCurrent?.('/app?view='+name);
  document.body.classList.toggle('member',!guest);
  if(guest)name='capture';
  document.querySelector('nav').hidden=guest;
  el('add').hidden=name==='capture';
  document.querySelectorAll('[data-panel]').forEach(panel=>panel.hidden=panel.dataset.panel!==name);
  document.querySelectorAll('nav button').forEach(b=>{
    if(b.dataset.view===name)b.setAttribute('aria-current','page');
    else b.removeAttribute('aria-current');
  });
  if(name!=='coach')el('player').pause();
  if(name==='capture'||name==='planning'){
    el(name==='capture'?'draftSlot':'planSlot').append(el('plan'));
    if(name==='planning'&&!reviewed){
      reviewed={entries:[],limit:book.limit,saved:book.spent};
      el('plan').hidden=false;
    }
  }
  el('heading').textContent=guest?'How much is left today?':titles[name];
  el('stamp').textContent=guest?'GUEST PREVIEW':new Date(book.date).toLocaleDateString('en-IN',
    {weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'})+' · IST';
  el('intro').textContent=guest?'Sign in to save expenses or try a local example.':'Add new expenses only. Your saved spending is included.';
  window.scrollTo(0,0);
}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>switchView(b.dataset.view));
function drawOverview(daily,month,week,groups){
  const n=daily.get(book.date), cap=Math.round(Number(book.limit)*100), left=cap-n;
  const count=(v,one,many)=>v+' '+(v===1?one:many);
  const days=[...daily.values()].filter(Boolean).length;
  const monthly=book.items.filter(x=>x.day.startsWith(book.date.slice(0,7))).length;
  const cards=[

    ['Spent today',n,count(book.items.filter(x=>x.day===book.date).length,'expense','expenses')],
    ['Last 7 days',week,count(days,'day','days')+' with expenses'],
    ['Month to date',month,count(monthly,'saved expense','saved expenses')]
  ];
  cards.forEach(([name,amount,hint],i)=>{

    const card=node('article','');
    card.append(node('span',name),node('strong',inr(amount)),node('small',hint));
    const icon=document.querySelector(['nav [data-view=journal] svg','nav [data-view=coach] svg','nav [data-view=planning] svg'][i]).cloneNode(true);
    card.firstChild.prepend(icon);
    el('metrics').append(card);
  });
  el('available').textContent=left<0?'Over budget today':'Available today';
  el('availableValue').textContent=inr(Math.abs(left));
  el('available').parentNode.parentNode.classList.toggle('over',left<0);
  el('usedToday').max=cap;
  el('usedToday').value=n;
  el('usage').textContent=Math.round(n/cap*100)+'% used';
  el('budgetNote').textContent=inr(n)+' spent of '+inr(cap)+(left<0?' · '+inr(-left)+' over limit':'');
  el('scanNow').onclick=()=>{
    switchView('capture');
    el('scanPanel').open=true;
    el('photo').focus();
  };
  const peak=Math.max(...daily.values(),1);
  const points=[...daily.values()].map((value,i)=>[50+i*100,130-value/peak*118]);
  const path='M'+points.map(p=>p.join(',')).join(' L');
  el('trend').innerHTML='<defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="#ff924c" stop-opacity=".33"/><stop offset="1" stop-color="#ff924c" stop-opacity="0"/></linearGradient></defs>'+
    '<path fill="url(#wash)" d="'+path+' L650 140 H50 Z"/><path stroke="#ff924c" stroke-width="3" vector-effect="non-scaling-stroke" fill="none" d="'+path+'"/>';
  function chart(bars){
    el('plot').classList.toggle('columns',bars);
    el('barMode').setAttribute('aria-pressed',String(bars));
    el('lineMode').setAttribute('aria-pressed',String(!bars));
  }
  el('barMode').onclick=()=>chart(true);
  el('lineMode').onclick=()=>chart(false);
  for(const [date,value] of daily){
    const day=new Date(date).toLocaleDateString('en-IN',{weekday:'short',timeZone:'UTC'});
    const button=node('button',''),bar=node('i','');
    bar.style.setProperty('--height',Math.max(3,value/peak*112)+'px');
    button.style.setProperty('--point',points[el('bars').childElementCount][1]+'px');
    const valueTag=node('small','₹'+(value/100).toLocaleString('en-IN'));
    valueTag.className='pointValue';
    button.append(valueTag);
    button.title=date+' · '+inr(value);
    button.setAttribute('aria-label',button.title);
    button.append(bar,node('span',day));
    button.onclick=()=>{
      for(const b of el('bars').children)b.setAttribute('aria-pressed',String(b===button));
      el('dayInfo').textContent=button.title+' · '+count(book.items.filter(x=>x.day===date).length,'entry','entries');
    };
    el('bars').append(button);
    if(date===book.date)button.click();
  }
  const colors=['#ff823c','#72d1bb','#a797ff','#71bcff','#f9d86b','#f28fac'];
  let angle=0;
  const stops=groups.map(([cat,value],i)=>{
    const row=node('div',''), dot=node('i','');
    dot.style.background=colors[i];
    row.append(dot,node('span',cat),node('b',inr(value)));
    el('mix').append(row);
    const start=angle;
    angle+=value/week*360;
    return colors[i]+' '+start+'deg '+angle+'deg';
  });
  if(week){
    el('ring').style.background='conic-gradient('+stops.join(',')+')';
    const ratio=Math.round(groups[0][1]/week*100)+'%';
    el('share').textContent=ratio;
    el('finding').textContent=groups[0][0]+' represents '+ratio+' of recorded spending.';
  }else el('finding').textContent='Save your first expense to see the breakdown.';
  for(const x of book.items.slice(0,3)){
    const row=node('div','');
    row.append(node('b',x.label),node('small',x.category+' · '+x.day),node('span',inr(Math.round(Number(x.amount)*100))));
    const badge=node('i',x.label.slice(0,1).toUpperCase());
    row.prepend(badge);
    el('recent').append(row);
  }
  if(!book.items.length)el('recent').textContent='No saved expenses yet.';
}
