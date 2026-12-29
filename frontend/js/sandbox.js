async function historyView(){
 const r=await api('/api/v3/orders');
 $('orders').replaceChildren();
 if(r.enabled)$('info').textContent='Test mode ready. Never enter real payment details.';
 for(const b of document.querySelectorAll('[data-plan]'))b.disabled=!r.enabled;
 for(const x of r.orders)line('orders',x.plan+' · '+money(x.amount)+' · '+x.id+' · '+(x.paid?'Verified test':'Unverified')+' · '+new Date(x.created*1000).toLocaleString())
}
function verify(proof){
 $('retry').hidden=false;$('retry').onclick=()=>verify(proof);
 run(async()=>{await api('/api/v3/verify',proof);$('retry').hidden=true;await historyView();msg('Verified sandbox payment. No real charge.')})
}
for(const b of document.querySelectorAll('[data-plan]'))b.onclick=()=>run(async()=>{
 if(!window.Razorpay)await new Promise((resolve,reject)=>{
 const tag=document.createElement('script');tag.src='https://checkout.razorpay.com/v1/checkout.js';tag.onload=resolve;tag.onerror=()=>reject(Error('Cannot load Razorpay. Check network.'));document.head.append(tag)
 });
 const plan=b.dataset.plan,data=await api('/api/v3/orders',{plan});
 new Razorpay({...data,name:'PaisaMitra',description:plan+' test order',handler:verify,modal:{ondismiss:()=>run(historyView)}}).open()
});
run(async()=>{if((await api('/journal')).name)await historyView()})
