import base64,io
from PIL import Image
def b64(path,maxw,q=82):
    i=Image.open(path).convert('RGB')
    if i.width>maxw:i=i.resize((maxw,int(i.height*maxw/i.width)),Image.LANCZOS)
    b=io.BytesIO();i.save(b,'JPEG',quality=q,optimize=True);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
logo=b64('/mnt/user-data/outputs/logo-colorido.jpg',600);tim=b64('/mnt/user-data/outputs/timbrado.jpg',1241,85)
s=open('/mnt/user-data/outputs/gerador-treino.html').read()
s=s.replace('/_blob/5e54e2b6acf483783a64bb38d42e179d',logo).replace('/_blob/78a2a5957b5e7ed6670a0b01c480a562',tim)
old="dl=window.claude?await claude.use('downloads'):null;"
new="dl=window.claude?await claude.use('downloads'):{save:async({filename,data})=>{const u=URL.createObjectURL(data),a=document.createElement('a');a.href=u;a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)}};"
assert old in s;s=s.replace(old,new)
a="Para ler o PDF, o texto dele é enviado ao Claude e usa o seu uso do Claude. Se isso não estiver disponível, o app procura os campos por palavras-chave."
assert a in s
s=s.replace(a,"O app lê o texto do PDF e procura os campos por palavras-chave, tudo no seu navegador. PDFs escaneados (só imagem) não são lidos: confira os valores antes de aplicar.")
s=s.replace("nota='O Claude não está disponível nesta visualização.';","nota='';")
old='<button class="btn s" id="bl" hidden>Carregar</button>';assert old in s
s=s.replace(old,old+'<button class="btn s" id="bx" hidden>Exportar dados</button><button class="btn s" id="bi" hidden>Importar dados</button><input type="file" id="bif" accept=".json,application/json" hidden>')
js="""
/* backup: levar alunos, cargas e banco de exercícios entre aparelhos */
$('bx').onclick=()=>{try{const d={v:3,alunos:ld(),cargas:lgl(),banco:DB,planos:rd(PLK),aval:avl(),modelo:rd(CTK),freq:rd('gt_freq'),acesso:rd('gt_acesso')},u=URL.createObjectURL(new Blob([JSON.stringify(d)],{type:'application/json'})),a=document.createElement('a');a.href=u;a.download='dados-gerador-treino-'+new Date().toISOString().slice(0,10)+'.json';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);$('msg').textContent='Arquivo de dados baixado. Guarde com cuidado: tem dados de saúde dos alunos.'}catch(e){$('msg').textContent='Não foi possível exportar.'}};
$('bi').onclick=()=>$('bif').click();
$('bif').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;try{const d=JSON.parse(await f.text());if(!d||typeof d!=='object'||(!d.alunos&&!d.banco&&!d.cargas&&!d.planos&&!d.aval&&!d.modelo&&!d.freq&&!d.acesso))throw 0;
 if(!confirm('Importar este arquivo? Alunos com o mesmo nome serão substituídos e o banco de exercícios será mesclado.'))return;
 if(d.alunos&&typeof d.alunos==='object'){const a=Object.assign(ld(),d.alunos);ST.setItem(KEY,JSON.stringify(a))}
 if(d.planos&&typeof d.planos==='object')ST.setItem(PLK,JSON.stringify(Object.assign(rd(PLK),d.planos)));
 if(d.freq&&typeof d.freq==='object')ST.setItem('gt_freq',JSON.stringify(csMerge('gt_freq',rd('gt_freq'),0,{o:d.freq,t:1})));
 if(d.acesso&&typeof d.acesso==='object')ST.setItem('gt_acesso',JSON.stringify(csMerge('gt_acesso',rd('gt_acesso'),0,{o:d.acesso,t:1})));
 if(d.modelo&&typeof d.modelo.t==='string')ST.setItem(CTK,JSON.stringify(csMerge(CTK,rd(CTK),0,{o:d.modelo,t:1})));
 if(d.aval&&typeof d.aval==='object')ST.setItem(AVK,JSON.stringify(csMerge(AVK,avl(),0,{o:d.aval,t:1})));
 if(d.cargas&&typeof d.cargas==='object'){const c=lgl();for(const n in d.cargas)c[n]=Object.assign(c[n]||{},d.cargas[n]);ST.setItem(LK,JSON.stringify(c))}
 if(d.banco&&typeof d.banco==='object'){const b=Object.assign({ed:{},add:[],del:[]},DB);Object.assign(b.ed,d.banco.ed||{});(d.banco.add||[]).forEach(x=>{if(!b.add.some(y=>y.n===x.n))b.add.push(x)});b.del=[...new Set([...(b.del||[]),...(d.banco.del||[])])];ST.setItem(BK,JSON.stringify(b))}
 location.reload()}catch(err){$('msg').textContent='Arquivo inválido. Use um arquivo exportado por este app.'}};
"""
i=s.rindex('</script>');s=s[:i]+js+s[i:]
# app instalável (versão web)
s=s.replace('<title>','<link rel="manifest" href="manifest-treinador.webmanifest">\n<link rel="apple-touch-icon" href="icons/apple-touch-icon-adm.png">\n<link rel="icon" type="image/png" href="icons/favicon.png">\n<meta name="apple-mobile-web-app-title" content="Treinador">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<title>',1)
i=s.rindex('</script>');s=s[:i]+"\nif('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost')&&!window.claude)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));\n"+s[i:]
open('/home/claude/sa/gerador-treino-independente.html','w').write(s)
