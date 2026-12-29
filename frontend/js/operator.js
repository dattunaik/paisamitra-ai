$('operator').onsubmit=e=>{e.preventDefault();run(async()=>{
 const token=val('token');$('token').value='';$('metrics').replaceChildren();
 const result=await api('/api/v3/metrics',{}, {'X-Admin':token});
 for(const [key,n] of Object.entries(result))line('metrics',key+' · '+(n??'—'))
})};
