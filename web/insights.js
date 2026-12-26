// Dates are already IST calendar labels. Never reinterpret them as browser-local days.
function analyse(items,day){
  const dates=Array.from({length:7},(_,i)=>new Date(Date.parse(day)-(6-i)*86400000).toISOString().slice(0,10));
  const daily=new Map(dates.map(d=>[d,0])), mix=new Map();
  let month=0, week=0;
  for(const x of items){
    const n=Number(x.amount.replace('.',''));
    if(x.day.slice(0,7)===day.slice(0,7)&&x.day<=day)month+=n;
    if(!daily.has(x.day))continue;
    daily.set(x.day,daily.get(x.day)+n);
    mix.set(x.category,(mix.get(x.category)||0)+n);
    week+=n;
  }
  return {daily,month,week,groups:[...mix].sort((a,b)=>b[1]-a[1])};
}
function projection(paise,percent,days){
  return Math.round(paise*percent*days/700);
}
const inr=n=>'₹'+(n/100).toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
function node(tag,value){
  const n=document.createElement(tag);
  n.textContent=value;
  return n;
}
function dashboard(){
  const {daily,month,week,groups}=analyse(book.items,book.date);
  el('insights').hidden=false;
  el('insights').open=book.items.length>0;
  const today=daily.get(book.date), limit=Math.round(Number(book.limit)*100);
  for(const [label,value] of [['Today',today],['Last 7 days',week],['Month to date',month]]){
    const card=node('div',label);
    card.append(node('strong',inr(value)));
    el('metrics').append(card);
  }
  const peak=Math.max(...daily.values(),1);
  for(const [date,n] of daily){
    const button=node('button','');
    const bar=node('i','');
    bar.style.height=Math.max(2,n/peak*84)+'px';
    button.append(bar,node('span',date.slice(-2)));
    button.title=date+' · '+inr(n);
    button.setAttribute('aria-label',button.title);
    button.onclick=()=>{
      for(const other of el('bars').children)other.classList.toggle('chosen',other===button);
      el('dayInfo').textContent=button.title+' · '+book.items.filter(x=>x.day===date).length+' entries';
    };
    el('bars').append(button);
  }
  el('basis').add(new Option('All spending',week));
  for(const [cat,n] of groups){
    const line=node('div',cat);
    line.append(node('b',inr(n)));
    const meter=node('progress','');
    meter.max=week;meter.value=n;
    meter.setAttribute('aria-label',cat);
    el('mix').append(line,meter);
    el('basis').add(new Option(cat,n));
  }
  el('finding').textContent=week?groups[0][0]+' accounts for '+Math.round(groups[0][1]*100/week)+'% of recorded spending over 7 days. Today is '+inr(Math.abs(limit-today))+(today>limit?' over budget.':' within budget.'):
    'Confirm an expense to see your breakdown.';
  function update(){
    const pct=Number(el('cut').value), n=Number(el('basis').value);
    el('rate').textContent=pct+'%';
    el('forecast').textContent=inr(projection(n,pct,30))+' in 30 days · '+inr(projection(n,pct,365))+' in 365 days';
  }
  el('cut').oninput=el('basis').onchange=update;
  update();
  for(const cat of book.categories){
    el('filter').add(new Option(cat,cat));
    el('catEdit').add(new Option(cat,cat));
  }
  const base={version:book.version,limit:book.limit};
  function list(){
    const term=el('search').value.trim().toLowerCase(), cat=el('filter').value;
    const records=el('records');
    records.replaceChildren();
    for(const x of book.items){
      if(cat&&x.category!==cat)continue;
      if(!(x.label+' '+x.day).toLowerCase().includes(term))continue;
      const row=node('div','');
      row.className='line';
      const title=node('div',x.label+' · ₹'+x.amount);
      title.append(node('small',x.day+' · '+x.category));
      const edit=node('button','Edit'), del=node('button','Delete');
      edit.onclick=()=>{
        el('titleEdit').value=x.label;
        el('amountEdit').value=x.amount;
        el('catEdit').value=x.category;
        el('fix').onsubmit=e=>{
          e.preventDefault();
          el('editor').close();
          change('/confirm',{...base,edit:{id:x.id,label:el('titleEdit').value,
            amount:el('amountEdit').value,category:el('catEdit').value}});
        };
        el('editor').showModal();
      };
      del.onclick=()=>{
        if(confirm('Delete '+x.label+' ₹'+x.amount+'? Unsaved drafts will be cleared.'))
          change('/confirm',{...base,remove:x.id});
      };
      row.append(title,edit,del);records.append(row);
    }
    if(!records.children.length)records.textContent='No matching expenses.';
  }
  el('closeEdit').onclick=()=>el('editor').close();
  el('search').oninput=el('filter').onchange=list;
  list();
}
