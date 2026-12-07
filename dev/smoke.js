// Teste rápido dos dois apps antes de publicar. Sai com código 1 se algo quebrar.
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const F=[];const ok=(c,m)=>{if(!c)F.push(m)};
const W=ms=>new Promise(r=>setTimeout(r,ms));
try{
const pg=await (await b.newContext({viewport:{width:390,height:844}})).newPage();pg.on('dialog',d=>d.accept());
pg.on('pageerror',e=>F.push('treinador: '+e.message));
await pg.addInitScript(()=>{if(!localStorage.getItem('gt_sb'))localStorage.setItem('gt_sb',JSON.stringify({url:'http://localhost:8766',key:'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'}))});
await pg.goto('http://localhost:8765/admin.html');await W(500);
await pg.fill('#gtE','w@x.com');await pg.fill('#gtP','senha123');await pg.click('#gtB');await W(1200);
ok(await pg.evaluate(()=>document.getElementById('gate').hidden),'treinador: login não abriu');
const cred=await pg.evaluate(async()=>{tab('A');alForm(null);$('an').value='Teste Smoke';$('asv').click();alPlan('Teste Smoke');$('sexo').value='f';$('idade').value='30';$('peso').value='65';$('altura').value='165';$('obj').value='hip';$('dias').value='3';$('go').click();svp();
 acOpen('Teste Smoke');await new Promise(r=>setTimeout(r,2500));const c=rd('gt_acesso');return{us:c.us['Teste Smoke'],pw:c.pw['Teste Smoke']}});
ok(cred.us&&cred.pw,'treinador: não gerou acesso do aluno');
for(const t of ['H','T','A','M']){await pg.evaluate(t=>tab(t),t);await W(200)}
const subs=await pg.evaluate(()=>FTG.flatMap(g=>g[2]));
for(const s of subs){await pg.evaluate(s=>afFicha('Teste Smoke',s,1),s);await W(150);
 const tx=await pg.evaluate(()=>document.body.innerText.length);ok(tx>200,'treinador: aba '+s+' vazia')}
const al=await (await b.newContext({viewport:{width:390,height:844}})).newPage();al.on('dialog',d=>d.accept());
al.on('pageerror',e=>F.push('aluno: '+e.message));
await al.goto('http://localhost:8765/app-aluno.html');await W(500);
await al.fill('#lu',cred.us);await al.fill('#lp',cred.pw);await al.click('#lb');await W(1500);
if(await al.$('#lgck')){await al.check('#lgck');await al.click('#lgok');await W(600)}
ok(await al.evaluate(()=>typeof P!=='undefined'&&!!P),'aluno: não entrou no app');
for(const v of ['treino','prog','aval','dieta','mais','aus']){await al.evaluate(v=>go(v),v);await W(150)}
await al.evaluate(()=>{go('treino');ini(0)});await W(300);
await al.evaluate(()=>{const q=(f,v)=>{const e=document.querySelector(`input[data-i="0"][data-k="0"][data-f="${f}"]`);if(e){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}};q(0,'40');q(1,'10');const b=document.querySelector('button[data-a="ck"][data-i="0"][data-k="0"]');if(b)b.click()});
await W(200);await al.evaluate(()=>document.querySelector('[data-a="fim"]').click());await W(800);
ok(await al.evaluate(()=>S.ses.length>0),'aluno: treino não foi salvo');
}catch(e){F.push('teste: '+e.message)}
await b.close();
if(F.length){console.log('FALHOU:\n- '+F.join('\n- '));process.exit(1)}else console.log('OK: treinador e aluno funcionando')})();
