document.querySelectorAll('.demo').forEach(btn=>btn.onclick=async()=>{
  btn.disabled=true;
  const msg=document.getElementById('message');
  msg.hidden=false;
  msg.textContent='Opening your sample account…';
  try{
    const res=await fetch('/journal/sample',{method:'POST',headers:{'X-Paisa':'1'}});
    if(!res.ok)throw Error((await res.json()).detail);
    location.replace(btn.id==='tour'?'/studio':'/app');
  }catch(e){msg.textContent=e.message;btn.disabled=false}
});

const dinner=document.getElementById('dinner');
dinner.oninput=()=>{const v=250-dinner.value;document.getElementById('dinnerOut').textContent='₹'+dinner.value+' dinner · ₹'+Math.abs(v)+(v>=0?' left after the ride':' short for the ride and dinner')};
dinner.oninput();
