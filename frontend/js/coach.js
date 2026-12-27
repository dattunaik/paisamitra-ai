const player=el('player'), dictate=el('dictate');
let lastTopic;
function clearCoach(){
  el('translationState').textContent='';
  el('original').open=false;
  player.pause();
  player.removeAttribute('src');
  player.load();
  player.hidden=el('reply').hidden=true;
  lastTopic=null;
}
function queryCoach(topic,speak=false){
  if(!speak)clearCoach();
  run(async()=>{
    const language=el('replyLang').value;
    const question=topic==='ask'?el('question').value:'';
    const result=await journal('/coach',{version:book.version,topic,language,question,speak});
    lastTopic=result.topic;
    el('topicTitle').textContent=document.querySelector('[data-topic="'+lastTopic+'"]').textContent;
    el('words').textContent=result.text;
    el('words').lang=result.fallback?'en-IN':language==='od-IN'?'or-IN':language;
    el('original').hidden=!result.english;
    el('sourceWords').textContent=result.english||'';
    el('hear').hidden=!!result.fallback;
    el('translationState').textContent=result.reason||(result.english?'Sarvam Translate · Amounts calculated locally':'');
    el('reply').hidden=false;
    if(speak){
      player.src='data:audio/wav;base64,'+result.audio;
      player.hidden=false;
      await player.play().catch(()=>{});
    }
  });
}
document.querySelectorAll('[data-topic]').forEach(btn=>btn.onclick=()=>{
  el('question').value='';
  queryCoach(btn.dataset.topic);
});
el('askCoach').onsubmit=e=>{e.preventDefault();queryCoach('ask');};
el('hear').onclick=()=>queryCoach(lastTopic,true);
el('replyLang').onchange=el('question').oninput=clearCoach;
let capture;
dictate.onclick=async()=>{
  if(capture?.state==='recording'){capture.stop();return;}
  clearCoach();
  busy(true);
  let input;
  try{
    input=await navigator.mediaDevices.getUserMedia({audio:true});
    capture=new MediaRecorder(input);
    const chunks=[];
    capture.ondataavailable=e=>chunks.push(e.data);
    capture.onstop=()=>{
      clearTimeout(timer);
      input.getTracks().forEach(t=>t.stop());
      dictate.textContent='Record question';
      const body=new FormData();
      body.append('language',el('replyLang').value);
      body.append('file',new Blob(chunks,{type:capture.mimeType.split(';')[0]}),'question');
      run(async()=>{el('question').value=(await send('/transcribe',body)).text;});
    };
    capture.start();
    const timer=setTimeout(()=>{if(capture.state==='recording')capture.stop();},15000);
    el('question').value='';
    dictate.disabled=false;
    dictate.textContent='Stop recording';
    statusBox.textContent='Listening for up to 15 seconds…';
  }catch{
    input?.getTracks().forEach(t=>t.stop());
    busy(false);
    statusBox.textContent='Microphone unavailable. Type a question instead.';
  }
};
