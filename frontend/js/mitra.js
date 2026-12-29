'use strict';
// Read-only tools and human-confirmed actions. Conversation stays in this tab.
const sumKey=(rows,key)=>rows.reduce((a,r)=>a+r[key],0);
function answer(text){
 line('conversation',text);while($('conversation').childElementCount>6)$('conversation').firstChild.remove()
}
function explain(){
 const p=s.projection,b=s.plan;
 return 'Lowest projected funds '+money(p.minimum)+' on '+p.lowDate+' less '+money(p.floor-p.held)+' for goals and buffer and '+money(p.held)+' reserved. '+money(b.events.filter(x=>x.kind==='pending'&&!x.paused).reduce((a,x)=>a+x.amount,0))+' pending income excluded. '+(p.gap?'Short by '+money(p.gap):money(p.cap)+' available now')+'.'
}
// Only send the requested time period and language. No provider calls or writes.
function spendingSummary(raw){
 const q=raw.normalize('NFC').trim().toLowerCase().replace(/\s+/g,' ');
 if(/[0-9౦-౯०-९]|yesterday|tomorrow|last month|next month|నిన్న|రేపు|पिछले महीने/.test(q))return null;
 const language=/[ఀ-౿]/.test(q)?'te-IN':/[ऀ-ॿ]/.test(q)?'hi-IN':'en-IN';
 const month=/this month|month to date|ఈ నెల|ఈనెల|इस महीने|इस माह/.test(q);
 const today=/today|ఈ రోజు|ఈరోజు|आज/.test(q);
 const top=/most|biggest|highest|top category|ఎక్కువ|అత్యధిక|सबसे|ज्यादा|ज़्यादा/.test(q);
 const spending=/spent|spend|खर्च|ख़र्च|ఖర్చ|category/.test(q);
 const balance=/money (is )?left|balance|remaining|budget left|how much (is )?left|మిగిల|మిగులు|बच[ेाी]|बाकी/.test(q);
 let topic;
 if(month && spending && top && !today)topic='month';
 else if(today && !month && (balance || (spending && top)))topic=balance?'today':'top_today';
 else if(/^(where|how much|what).*(spent|spend).*this month[?.]*$/.test(q)&& !today && !/can |could |should |will |on |at /.test(q))topic='month';
 if(topic)return '/journal/summary?topic='+topic+'&language='+language;
 return null;
}
function askLocal(raw){
 const summary=spendingSummary(raw);
 if(summary)return run(async()=>answer((await api(summary)).text));
 if(draft4(raw))return;
 const q=raw.toLowerCase().replace(/[౦-౯०-९]/g,c=>String(c.charCodeAt(0)-(c>='౦'?3174:2406))).replace(/,/g,'').trim();
 const numbers=q.match(/\d+(?:\.\d+)?/g)||[];
 if(numbers.length>1||/-\s*\d|\d+\.\d{3}|\d\s*(k\b|lakh|crore|thousand|hundred)/.test(q))return answer('Use one positive amount in full digits, such as ₹1200.50.');
 const n=Number(numbers[0]),p=s.projection;
 if(/late|delay/.test(q)){
  if(!Number.isInteger(n)||n<1||n>30)return answer('How many extra days? Try “Salary 10 days late”.');
  return run(async()=>{
   const d=await api('/api/v3/delay?days='+n);
   answer('If payday moves '+n+' days, your low is '+money(d.minimum)+' on '+d.lowDate+'. '+(d.gap?'You would miss your floor by '+money(d.gap):'Remaining room '+money(d.cap))+'. Your actual plan is unchanged.')
  })
 }
 if(/why|explain|ఎందుకు|क्यों/.test(q))return answer(explain());
 if(/bill|rent|emi/.test(q))return answer('Scheduled bills through payday total '+money(sumKey(p.rows,'bills'))+'. '+p.rows.filter(x=>x.bills).map(x=>x.date+' · '+money(x.bills)).join(', '));
 if(/hold|reserved/.test(q))return answer('Active holds total '+money(p.held)+'. Use Money set aside to release one or record it as spent.');
 const days=['sunday','monday','tuesday','wednesday','thursday','friday','saturday'];
 let d=s.today,idx=days.findIndex((x,i)=>[x,['ఆదివారం','సోమవారం','మంగళవారం','బుధవారం','గురువారం','శుక్రవారం','శనివారం'][i],['रविवार','सोमवार','मंगलवार','बुधवार','गुरुवार','शुक्रवार','शनिवार'][i]].some(w=>q.includes(w)));
 if(/weekend|next week|వారాంత|सप्ताहांत/.test(q))return answer('Choose the exact date in the purchase planner.');
 if(idx>=0){
  const row=p.rows.find(r=>r.date>=s.today&&new Date(r.date).getUTCDay()===idx);
  if(!row)return answer('That weekday is outside this forecast. Choose a date before payday.');
  if(numbers.length)$('price').value=n;
  $('when').value=row.date;compare();
  return answer(row.date+' · '+$('verdict').textContent+' Verify the date before reserving.');
 }
 if(/weekly|leak|top|week/.test(q)){
  const top=Object.entries(s.insights.week).sort((a,b)=>b[1]-a[1])[0];
  return answer(top?top[0]+' leads the last seven days at '+money(top[1])+'. '+s.insights.recurring.length+' repeat patterns deserve review.':'No recorded expenses in the last seven days.')
 }
 if(/tomorrow|రేపు|कल/.test(q)){
  const v=numbers.length?Math.round(n*100):price(),rows=p.rows.slice(1);
  if(!rows.length||!v)return answer('Enter a price and confirm funds for the next pay cycle if needed.');
  const room=Math.min(...rows.map(x=>x.low))-p.floor;
  return answer(p.rows[0].low<p.floor?'Today already falls below your protected amount. Review the calendar.':'Tomorrow, '+money(v)+' would leave '+money(room-v)+' relative to your protected floor. This is a comparison only.')
 }
 if(/buy|spend|afford|what about|खर्च|ఖర్చు/.test(q)&&n>0&&n<100000000){
  if(/friday|monday|tuesday|wednesday|thursday|saturday|sunday|next|later/.test(q))return answer('Choose your exact future date in the purchase planner.');
  $('when').value=s.today;$('price').value=n;compare();answer('Today · '+money(price())+' · '+$('verdict').textContent+' Check the purchase name before reserving.');
  return
 }
 answer('Try “Can I spend 2000?”, “What about tomorrow?”, “Why?”, “Bills”, “Top category”, or “Salary 10 days late”.')
}
$('chat').onsubmit=e=>{e.preventDefault();const q=val('promptText');if(q){answer('You · '+q);$('promptText').value='';askLocal(q)}};
for(const label of ['Why?','Salary 10 days late','Top category','Bills','I spent 500 on petrol'])btn($('quick'),label,()=>askLocal(label));
$('clearChat').onclick=()=>$('conversation').replaceChildren();
$('eventForm').onsubmit=e=>{
 e.preventDefault();
 const data={kind:val('type'),amount:Math.round(Number(val('cost'))*100),name:val('template'),date:s.today,repeat:val('type')==='bill'?'monthly':'once'};
 dialog('Add '+data.name+'?',money(data.amount)+(data.kind==='bill'?' due today and monthly.':' protected immediately until paused or removed.')+' Check for existing entries first.','Add to calendar',()=>change('event',data))
};
$('emi').onsubmit=e=>{
 e.preventDefault();
 const v=Number(val('principal')),m=Number(val('months')),rate=Number(val('apr'))/1200;
 const monthly=rate?v*rate/(1-Math.pow(1+rate,-m)):v/m;
 $('estimate').textContent='Monthly '+money(Math.round(monthly*100))+' · Total '+money(Math.round(monthly*m*100))+' · Interest '+money(Math.round((monthly*m-v)*100))+'. Fixed monthly rate, no fees. Simulation only.'
};

let recorder;
$('dictate').onclick=async()=>{
 if(recorder?.state==='recording'){recorder.stop();return}
 if(!confirm('Send up to 15 seconds of audio to Sarvam? Credits may be used.'))return;
 let stream;
 try{
  stream=await navigator.mediaDevices.getUserMedia({audio:true});
  const rec=new MediaRecorder(stream);recorder=rec;
  const chunks=[];
  rec.ondataavailable=e=>chunks.push(e.data);
  rec.onstop=async()=>{
   stream.getTracks().forEach(x=>x.stop());$('dictate').textContent='Record';
   try{
    const body=new FormData();body.append('file',new Blob(chunks,{type:rec.mimeType}),'voice.webm');body.append('language',val('speech'));
    const r=await fetch('/transcribe',{method:'POST',body});const result=await r.json();
    if(!r.ok)throw Error(result.detail);
    $('promptText').value=result.text;$('answer').textContent='Review your transcript and select Ask.'
   }catch(e){msg(e.message)}
  };
  rec.start();$('dictate').textContent='Stop recording';
  setTimeout(()=>{if(rec.state==='recording')rec.stop()},15000)
 }catch(e){stream?.getTracks().forEach(x=>x.stop());msg(e.message)}
};
