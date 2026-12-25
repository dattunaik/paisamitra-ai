const el = id => document.getElementById(id);
const note = el('note'), statusBox = el('status'), rows = el('rows');
let recorder, clock, stream;
function busy(on) {
  document.querySelectorAll('input,textarea,button,select').forEach(node => node.disabled = on);
  el('calculate').disabled = on || !rows.children.length;
}
function reset() {
  el('meter').hidden=true;
  rows.replaceChildren();
  el('calculate').disabled = true;
  el('result').textContent = 'Check your statement before extracting.';
  statusBox.textContent = '';
}
function show(entries) {
  reset();
  for (const entry of entries) {
    const line = document.createElement('div');
    line.className = 'entry';
    line.innerHTML = '<label>Expense<input maxlength="80" required></label><label>Amount (₹)<input type="number" min="0.01" step="0.01" required></label>';
    const [label,amount] = line.querySelectorAll('input');
    label.value = entry.label;
    amount.value = entry.rupees ?? '';
    line.insertAdjacentHTML('beforeend', '<label>When<select required><option value="">Choose day</option><option value="today">Today</option><option value="yesterday">Yesterday</option><option value="earlier">Earlier</option></select></label><button type="button" class="light">Remove</button>');
    line.querySelector('select').value = entry.day === 'unknown' ? '' : entry.day ?? 'today';
    if (!amount.value) amount.placeholder='Enter amount';
    line.querySelector('button').onclick=()=>{
      line.remove();
      if(!rows.children.length) reset();
      else el('review').oninput();
    };
    rows.append(line);
  }
  el('result').textContent = 'Check each row. Fill in any missing amounts.';
  busy(false);
}
async function send(path, body) {
  const options = body instanceof FormData ? {body} : {body:JSON.stringify(body),headers:{'Content-Type':'application/json'}};
  const response = await fetch(path,{method:'POST',...options,signal:AbortSignal.timeout(48000)});
  const data = await response.json();
  if (!response.ok) throw Error(typeof data.detail==='string'?data.detail:'Check the amounts and statement length.');
  return data;
}
async function run(job) {
  busy(true);
  statusBox.textContent = 'Working…';
  try {await job(); statusBox.textContent='';}
  catch (e) {statusBox.textContent=e.message;}
  finally {busy(false);}
}
note.oninput = reset;
el('clear').onclick = () => {note.value='';el('limit').value='1000';reset();};
el('sample').onclick = () => {
  note.value='Local example · Petrol ₹500 and lunch ₹200';
  el('limit').value='1000';
  show([{label:'Petrol',rupees:500},{label:'Lunch',rupees:200}]);
};
el('extract').onclick = () => {
  if (!note.value.trim()) {statusBox.textContent='Record or type a statement first.';return;}
  reset();
  run(async()=>{
    const text=note.value.trim();
    const {suggestion}=await send('/normalize',{text});
    if(suggestion!==text){
      if(!confirm('Check the suggested amounts before sending to Sarvam. Cancel to edit.\n\n'+suggestion)){
        el('result').textContent='Edit the transcript and try again.';
        return;
      }
      note.value=suggestion;
    }
    show((await send('/extract',{text:note.value})).entries);
  });
};
el('review').oninput=()=>{el('meter').hidden=true;el('result').textContent='Recalculate after editing.';};
el('review').onsubmit = e => {
  e.preventDefault();
  if(!rows.children.length)return;
  const entries = Array.from(rows.children,line=>{
    const [label,amount] = line.querySelectorAll('input');
    return {day:line.querySelector("select").value,label:label.value,rupees:amount.value};
  });
  run(async()=>{
    const r = await send('/review',{limit:el('limit').value,entries});
    const meter=el('meter');
    meter.max=Number(el('limit').value);
    meter.value=Number(r.total);
    meter.hidden=false;
    el('result').textContent='Today ₹'+r.total+' · '+(r.status==='at limit'?'At limit':'₹'+r.difference+' '+r.status);
  });
};
const mic=el('mic');
mic.onclick=async()=>{
  if(recorder?.state==='recording'){recorder.stop();return;}
  busy(true);
  try{
    stream=await navigator.mediaDevices.getUserMedia({audio:true});
    recorder=new MediaRecorder(stream);
    const chunks=[];
    recorder.ondataavailable=e=>chunks.push(e.data);
    recorder.onstop=()=>{
      clearTimeout(clock);
      stream.getTracks().forEach(t=>t.stop());
      mic.textContent='Record up to 20 seconds';
      reset();note.value='';
      const body=new FormData();
      body.append('file',new Blob(chunks,{type:recorder.mimeType.split(';')[0]}),'note');
      body.append('language',el('lang').value);
      run(async()=>{note.value=(await send('/transcribe',body)).text;});
    };
    recorder.start();mic.disabled=false;mic.textContent='Stop and transcribe';
    statusBox.textContent='Recording…';
    clock=setTimeout(()=>{if(recorder.state==='recording')recorder.stop()},20000);
  }catch{
    stream?.getTracks().forEach(t=>t.stop());
    busy(false);statusBox.textContent='Microphone unavailable. Allow access in Chrome or type your statement.';
  }
};
