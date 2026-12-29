async function journal(path,body){
  const res=await fetch('/journal'+path,body?{
    method:'POST', headers:{'Content-Type':'application/json','X-Paisa':'1'},body:JSON.stringify(body)
  }:{cache:'no-store'});
  const data=await res.json();
  if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'Check the username, password and expense fields.');
  return data;
}
function change(path,body){
  run(async()=>{
    await journal(path,body);
    location.replace(path==='/logout'?'/':path==='/access'?'/discover':'/app');
  });
}
el('access').onsubmit=e=>{
  e.preventDefault();
  change('/access',{mode:e.submitter.value,name:el('username').value,password:el('password').value});
};
el('toggle').onclick=()=>{
  if(book.name)change('/logout',{});
  else el('login').hidden=!el('login').hidden;
};
el('save').onclick=()=>{
  if(!reviewed||!book.name)return;
  if(reviewed.entries.some(x=>x.day==='earlier')){
    statusBox.textContent='Earlier is preview only. Remove that row before saving or select the correct day.';
    return;
  }
  if(confirm('Save these new expenses and daily limit to '+book.name+'?')){
    change('/confirm',{version:book.version,entries:reviewed.entries,limit:reviewed.limit});
  }
};
function renderBook(){
  el('book').hidden=false;
  if(!book.name){
    switchView('capture');
    if(location.search){
      el('login').hidden=false;
      const join=location.search==='?join';
      el('password').autocomplete=join?'new-password':'current-password';
      if(join)el('access').prepend(el('username').parentElement,el('password').parentElement,el('access').querySelector('[value=register]'));
      el('heading').textContent=join?'Create an account':'Welcome back';
      if(['?login','?join'].includes(location.search)){
       document.body.classList.add('access4');
       const form=el('access'),card=el('login');
       card.prepend(el('heading'));card.append(el('status'));
       document.body.append(card);
       const back=document.createElement('a');back.href='/';back.textContent='₹　PaisaMitra';card.prepend(back);
       form.querySelector('[value='+(join?'login':'register')+']').remove();
       const swap=document.createElement('a');swap.href=join?'/app?login':'/app?join';swap.textContent=join?'Already registered? Sign in':'New here? Create an account';card.append(swap);
       const show=document.createElement('button');show.type='button';show.textContent='Show password';
       show.onclick=()=>{const p=el('password');p.type=p.type==='password'?'text':'password';show.textContent=p.type==='password'?'Show password':'Hide password'};
       el('password').parentElement.after(show);
       const demo=document.createElement('a');demo.href='/discover';demo.textContent='Explore fictional profiles →';card.append(demo)
      }
      el('username').focus();
    }
    return;
  }
  el('identity').textContent=book.name.startsWith('sample-')?'Sample account':book.name;
  el('toggle').textContent='Sign out';
  el('limit').value=book.limit;
  el('hint').textContent=book.date+' IST · ₹'+Math.abs(Number(book.left)).toFixed(2)+
    (Number(book.left)<0?' over limit':' remaining')+' · ₹'+book.limit+' daily limit';
  el('history').hidden=false;
  el('history').querySelector('h2').textContent='Saved expenses ('+book.items.length+')';
  dashboard();
  const tab=new URLSearchParams(location.search).get('view');
  if(location.search.includes('settings=1')){el('preferences').open=true;setTimeout(()=>el('preferences').scrollIntoView({block:'center'}),250)}
  switchView(Object.hasOwn(titles,tab)?tab:'overview');
  el("voiceCoach").hidden=false;
  reviewed={entries:[],limit:book.limit,saved:book.spent};
  el('plan').hidden=false;
  el('result').textContent='Add new expenses only. Saved spending is included.';
}
switchView('capture');
window.addEventListener('DOMContentLoaded',()=>run(async()=>{book=await journal('');renderBook();if(book.name)await loadPlan();}));
