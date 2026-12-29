'use strict';
function onboarding(){
 const part=location.hash, empty=$('empty');
 if(!s||!s.name)return;
 $('portfolio').hidden=part!=='#money';
 $('work4').hidden=part==='#money';
 if(part==='#money'){portfolio().catch(e=>msg(e.message));scrollTo(0,0);return}
 if(s.projection)return;
 const assistant=part==='#assistant',purchase=part==='#ask';
 $('hello').textContent=assistant?'Ask Mitra':purchase?'Check a purchase':'Welcome, '+s.name+'.';
 empty.innerHTML='<div class="row g-3"><div class="col-lg-7"><section class="sea h-100"><small>Start here · Personal workspace</small><h2>Plan your next payday</h2><p>Set your available cash, daily essentials and protected amount to unlock a dated forecast.</p><button class="cta" id="begin4">Set up my budget →</button> <button id="demo4">Explore a sample</button></section></div><div class="col-lg-5"><section class="h-100" id="first4"></section></div></div>';
 $('begin4').onclick=()=>location.assign('/studio?tab=plan&setup=1');
 $('demo4').onclick=async()=>{if(confirm('Sign out and open a separate fictional demo? Your saved journal stays here.')){await api('/journal/logout',{});sessionStorage.removeItem('pmDraft');location.replace('/discover')}};
 const first=$('first4');
 if(assistant){
 first.innerHTML='<h2>What would you like to check?</h2><p>Explore confirmed spending while your forecast is waiting for setup.</p><div id="answer4" aria-live="polite"></div>';
 for(const [q,test] of [['Today',x=>x.day===s.today],['This month',x=>x.day.startsWith(s.today.slice(0,7))]]){
 btn(first,q,()=>{const rows=s.items.filter(test);$('answer4').textContent=q+' · '+money(rows.reduce((n,x)=>n+Math.round(Number(x.amount)*100),0))+' across '+rows.length+' expenses.'})}
 }else if(purchase){
 first.innerHTML='<h2>Quick comparison</h2><p>One-off calculation only. Excludes future bills.</p><form id="try4"><label>Available (₹)<input type="number" min="0" step=".01" required></label><label>Keep aside (₹)<input type="number" min="0" step=".01" required></label><label>Price (₹)<input type="number" min=".01" step=".01" required></label><button>Compare</button><p role="status" id="result4"></p></form>';
 $('try4').onsubmit=e=>{e.preventDefault();const [a,b,c]=Array.from(first.querySelectorAll('input'),x=>Math.round(x.value*100)),v=a-b-c;$('result4').textContent=v<0?'Short by '+money(-v):money(v)+' left after your reserve.'}
 }else first.innerHTML='<small>Get started</small><h2>Your first steps</h2><p><a href="/app?view=capture">01　Record an expense →</a></p><p><a href="#money">02　Add income and accounts →</a></p><p><a href="/app?view=goals">03　Choose a savings goal →</a></p>';
}
window.addEventListener('hashchange',onboarding);
