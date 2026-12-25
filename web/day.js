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
    const remove=line.querySelector('button');
    remove.replaceChildren(el('remove').content.cloneNode(true));
    const nameRemove=()=>remove.setAttribute('aria-label','Remove '+label.value);
    label.oninput=nameRemove;
    nameRemove();
    remove.onclick=()=>{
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
    const percent=100*Number(r.total)/Number(el('limit').value);
    meter.style.setProperty('--used',Math.min(percent,100)+'%');
    meter.style.setProperty('--ink',r.status==='over'?'#ffae84':'#c8f497');
    meter.textContent=percent>999?'999%+':percent.toFixed(0)+'%';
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
      stopDisplay();
      reset();note.value='';
      const body=new FormData();
      body.append('file',new Blob(chunks,{type:recorder.mimeType.split(';')[0]}),'note');
      body.append('language',el('lang').value);
      run(async()=>{note.value=(await send('/transcribe',body)).text;});
    };
    recorder.start();mic.disabled=false;startDisplay();
    statusBox.textContent='Recording…';
    clock=setTimeout(()=>{if(recorder.state==='recording')recorder.stop()},20000);
  }catch{
    stopDisplay();
    stream?.getTracks().forEach(t=>t.stop());
    busy(false);statusBox.textContent='Microphone unavailable. Allow access in Chrome or type your statement.';
  }
};

const pen=document.querySelector('canvas').getContext('2d');
let context,frame;
function draw(samples){
  pen.clearRect(0,0,640,110);
  pen.fillStyle='#caf89e';
  for(let i=0;i<64;i++){
    const height=samples?Math.min(106,4+Math.abs(samples[i*4]-128)*2):
      5+Math.pow(Math.sin(i*.38),2)*Math.sin(i*Math.PI/64)*58;
    pen.fillRect(i*10+2,55-height/2,5,height);
  }
}
function startDisplay(){
  mic.classList.add('live');
  el('caption').textContent='Stop and transcribe';
  try{
    context=new AudioContext();
    const analyser=context.createAnalyser();
    analyser.fftSize=256;
    context.createMediaStreamSource(stream).connect(analyser);
    const data=new Uint8Array(256);
    function paint(){
      analyser.getByteTimeDomainData(data);
      draw(data);
      frame=requestAnimationFrame(paint);
    }
    paint();
  }catch{ /* Recording remains available without the visualizer. */ }
}
function stopDisplay(){
  mic.classList.remove('live');
  el('caption').textContent='Record up to 20 seconds';
  cancelAnimationFrame(frame);
  context?.close().catch(()=>{});
  context=null;
  draw();
}
draw();
