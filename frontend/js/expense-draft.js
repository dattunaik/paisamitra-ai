'use strict';
// Explicit review is required. Interpretation never posts a journal change on its own.
function draft4(raw){
 const q=raw.trim();
 const m=q.match(/^(?:I )?(?:spent|paid) (?:₹|rs\.?\s*)?(\d+(?:\.\d{1,2})?) (?:on|for) ([^0-9!?]{1,60})$/i);
 if(!m)return false;
 const amount=Number(m[1]),name=m[2].trim();
 if(!name||amount<=0||amount>=100000000||/yesterday|tomorrow|last | and /i.test(name)){
  answer('Use one expense for today. Example: I spent 500 on petrol.');return true
 }
 run(async()=>{
  const journal=await api('/journal');
  if(journal.version!==s.version)throw Error('Your journal changed. Refresh before continuing.');
  const duplicate=s.items.some(x=>x.day===s.today&&Number(x.amount)===amount&&x.label.toLowerCase()===name.toLowerCase());
  dialog('Add expense for today?',(duplicate?'Possible duplicate. ':'')+name+' · '+money(Math.round(amount*100))+' · '+s.today+'. This updates your journal and forecast.','Confirm expense',()=>run(async()=>{
   await api('/journal/confirm',{version:journal.version,limit:journal.limit,entries:[{label:name,rupees:m[1],day:'today'}]});
   s=await api('/api/v1/forecast');draw();answer('Recorded '+name+' · '+money(Math.round(amount*100))+'.');
  }))
 });
 return true
}
