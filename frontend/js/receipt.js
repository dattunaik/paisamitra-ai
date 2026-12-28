(() => {
  const info = el('scanInfo');
  async function scan() {
    if (!book.name) throw Error('Sign in to scan or try the sample total.');
    const file = el('photo').files[0];
    if (!file || !['image/jpeg','image/png'].includes(file.type) || file.size > 4194304)
      throw Error('Choose a JPG or PNG up to 4 MB.');
    const bitmap = await createImageBitmap(file);
    const canvas = document.createElement('canvas');
    const scale = Math.min(1, 1600 / Math.max(bitmap.width,bitmap.height));
    canvas.width = Math.round(scale * bitmap.width);
    canvas.height = Math.round(scale * bitmap.height);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = 'white';
    ctx.fillRect(0,0,canvas.width,canvas.height);
    ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);
    bitmap.close();
    const png = await new Promise(resolve => canvas.toBlob(resolve));
    if (!png || png.size > 4194304) throw Error('Crop the image to just the receipt.');
    const body = new FormData();
    body.append('file',png,'receipt.png');
    const r = await fetch('/receipt',{method:'POST',headers:{'X-Paisa':'1'},body,signal:AbortSignal.timeout(140000)});
    const data = await r.json();
    if (!r.ok) throw Error(typeof data.detail === 'string' ? data.detail : 'Unable to scan.');
    return data;
  }
  function load(sample) {
    if ((rows.childElementCount || note.value.trim()) && !confirm('Replace the current draft?')) return;
    run(async () => {
      info.textContent = 'Reading receipt…';
      try {
        const entry = sample ? {label:'Mitra Cafe',rupees:'315.00',day:'unknown'} : await scan();
        note.value = '';
        show([entry]);
        info.textContent = (sample?'Offline example · ':'Scan · ') + entry.label + ' · ₹' + entry.rupees +
          ' — verify the amount and choose When in the review panel.';
        el('photo').value = '';
        const match=book.items?.filter(x=>Number(x.amount)===Number(entry.rupees)&&x.label.trim().toLowerCase()===entry.label.trim().toLowerCase());
        if(match?.length) info.textContent+=' Possible duplicate on '+match[0].day+'. Review the journal first.';
        rows.querySelector('select').focus();
      } catch(e) { info.textContent = e.message; }
    });
  }
  el('tryBill').onclick = () => load(true);
  el('scan').onclick = () => load(false);
  el('photo').onchange = () => info.textContent = '';
  const goalInfo = el('goalInfo');
  el('goal').onsubmit = e => {
    e.preventDefault();
    const paise = id => Math.round(el(id).valueAsNumber * 100);
    const gap = Math.max(0, paise('targetMoney') - paise('savedMoney'));
    const daily = Math.ceil(gap / el('daysLeft').valueAsNumber) / 100;
    el('reserve').value = daily.toFixed(2);
    el('projection').textContent = '';
    goalInfo.textContent = gap ? '₹'+daily.toFixed(2)+' a day, rounded up to the nearest paise. Check a purchase below.' : 'Goal reached. Reserve set to ₹0.00.';
  };
  el('goal').oninput = () => {
    goalInfo.textContent = 'Apply again to update the reserve.';
    el('projection').textContent = '';
  };
  el('scenario').addEventListener('reset',()=> goalInfo.textContent = '');
  el('reserve').addEventListener('input',()=> goalInfo.textContent = '');
  for (const id of ['clear','sample','note','extract']) {
    el(id)?.addEventListener(id==='note'?'input':'click',()=>info.textContent='');
  }
})();
