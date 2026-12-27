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
    location.reload();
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
  if(!book.name){switchView('capture');return;}
  el('identity').textContent=book.name;
  el('toggle').textContent='Sign out';
  el('limit').value=book.limit;
  el('hint').textContent=book.date+' IST · ₹'+Math.abs(Number(book.left)).toFixed(2)+
    (Number(book.left)<0?' over limit':' remaining')+' · ₹'+book.limit+' daily limit';
  el('history').hidden=false;
  el('history').querySelector('h2').textContent='Saved expenses ('+book.items.length+')';
  dashboard();
  switchView('overview');
  el("voiceCoach").hidden=false;
  reviewed={entries:[],limit:book.limit,saved:book.spent};
  el('plan').hidden=false;
  el('result').textContent='Add new expenses only. Saved spending is included.';
}
switchView('capture');
run(async()=>{book=await journal('');renderBook();});
