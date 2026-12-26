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
  else el('access').hidden=!el('access').hidden;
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
  if(!book.name)return;
  el('identity').textContent=book.name+' · ₹'+book.spent+' spent today';
  el('toggle').textContent='Sign out';
  el('limit').value=book.limit;
  el('hint').textContent=book.date+' IST · ₹'+Math.abs(Number(book.left)).toFixed(2)+
    (Number(book.left)<0?' over limit':' remaining')+' · ₹'+book.limit+' daily limit';
  el('history').hidden=false;
  el('history').querySelector('summary').textContent='Saved expenses ('+book.items.length+')';
  for(const item of book.items){
    const row=document.createElement('div');
    row.className='line';
    const label=document.createElement('span');
    label.textContent=item.day+' · '+item.label+' · ₹'+item.amount;
    const del=document.createElement('button');
    del.textContent='Delete';
    del.onclick=()=>{
      if(confirm('Delete '+item.label+' ₹'+item.amount+'? Any unsaved draft will be cleared.'))
        change('/confirm',{version:book.version,limit:book.limit,remove:item.id});
    };
    row.append(label,del);
    el('records').append(row);
  }
  reviewed={entries:[],limit:book.limit,saved:book.spent};
  el('plan').hidden=false;
  el('result').textContent='Add new expenses only. Saved spending is included.';
}
run(async()=>{book=await journal('');renderBook();});
