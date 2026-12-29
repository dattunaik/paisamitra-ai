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
  drawOverview(daily,month,week,groups);
  el('basis').add(new Option('All spending',week));
  for(const [cat,n] of groups)el('basis').add(new Option(cat,n));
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
    if(!records.children.length)records.textContent=book.items.length?'No matching expenses.':'Your journal is ready. Choose Add expense to record your first purchase.';
  }
  el('closeEdit').onclick=()=>el('editor').close();
  el('search').oninput=el('filter').onchange=list;
  list();
}
