# Supabase simulado (auth + PostgREST mínimo) para testes
import json,hashlib,uuid,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs,unquote
UID='11111111-1111-1111-1111-111111111111';EMAIL='w@x.com';PW='senha123'
T={'docs':{},'pub':{},'prog':{},'estado':{},'fotos':{},'erros':{}};TOK={};MED={}
def eqs(q):return {k:v[0][3:] for k,v in q.items() if v[0].startswith('eq.')}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def cors(self):
        self.send_header('Access-Control-Allow-Origin','*');self.send_header('Access-Control-Allow-Headers','*');self.send_header('Access-Control-Allow-Methods','GET,POST,DELETE,PATCH,OPTIONS')
    def out(self,code,obj=None):
        b=b'' if obj is None else json.dumps(obj).encode()
        self.send_response(code);self.cors();self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_OPTIONS(self):self.send_response(204);self.cors();self.end_headers()
    def body(self):
        n=int(self.headers.get('Content-Length') or 0);return json.loads(self.rfile.read(n) or b'null')
    def user(self):
        a=self.headers.get('Authorization','')[7:];return TOK.get(a)
    def do_POST(self):
        u=urlparse(self.path);q=parse_qs(u.query)
        if u.path.startswith('/storage/v1/object/midia/'):
            if not self.user():return self.out(401,{'message':'jwt'})
            n=int(self.headers.get('Content-Length') or 0);data=self.rfile.read(n);MED[u.path.split('/midia/',1)[1]]=(data,self.headers.get('Content-Type'));return self.out(200,{'Key':'midia/x'})
        b=self.body()
        if u.path=='/auth/v1/token':
            g=q['grant_type'][0]
            if g=='password' and not(b.get('email')==EMAIL and b.get('password')==PW):return self.out(400,{'error':'invalid_grant','error_description':'Invalid login credentials'})
            if g=='refresh_token' and b.get('refresh_token') not in TOK.values() and not str(b.get('refresh_token')).startswith('r-'):return self.out(400,{'error_description':'Invalid Refresh Token'})
            at='a-'+uuid.uuid4().hex;TOK[at]=UID
            return self.out(200,{'access_token':at,'refresh_token':'r-'+uuid.uuid4().hex,'expires_in':3600,'user':{'id':UID,'email':EMAIL}})
        if u.path=='/rest/v1/rpc/log_erro':
            o=self.user() or (T['pub'].get(b.get('p_k')) or {}).get('owner')
            if not o:return self.out(200,False)
            i=len(T['erros'])+1;T['erros'][i]={'id':i,'owner':o,'created_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'app':b['p_app'],'k':b.get('p_k'),'ver':b.get('p_ver'),'msg':b['p_msg'][:500],'src':b.get('p_src'),'n':1};return self.out(200,True)
        if u.path=='/rest/v1/rpc/aluno_get':
            r=T['pub'].get(b['p_k']);return self.out(200,r['d'] if r else None)
        if u.path=='/rest/v1/rpc/aluno_send':
            r=T['pub'].get(b['p_k'])
            if not b.get('p_c','').startswith('GP1.'):return self.out(400,{'message':'codigo invalido'})
            if not r or r['tk']!=hashlib.sha256((b.get('p_tk') or '').encode()).hexdigest():return self.out(400,{'message':'acesso invalido'})
            T['prog'][b['p_k']]={'k':b['p_k'],'owner':r['owner'],'id':str(uuid.uuid4()),'c':b['p_c']};T['estado'][b['p_k']]=b['p_c'];return self.out(200,True)
        if u.path=='/rest/v1/rpc/aluno_estado':
            r=T['pub'].get(b['p_k'])
            if not r or r['tk']!=hashlib.sha256((b.get('p_tk') or '').encode()).hexdigest():return self.out(200,None)
            return self.out(200,T['estado'].get(b['p_k']))
        if u.path.startswith('/rest/v1/rpc/aluno_foto_'):
            r=T['pub'].get(b['p_k']);ok=r and r['tk']==hashlib.sha256((b.get('p_tk') or '').encode()).hexdigest();op=u.path.rsplit('_',1)[1]
            if op=='list':return self.out(200,sorted([{'id':f['id'],'d':f['d'],'pose':f['pose'],'created_at':''} for f in T['fotos'].values() if f['k']==b['p_k']],key=lambda x:(x['d'],x['pose'])) if ok else [])
            if op=='get':f=T['fotos'].get(b['p_k']+'|'+b['p_id']);return self.out(200,f['img'] if ok and f else None)
            if not ok:return self.out(400,{'message':'acesso invalido'})
            if op=='put':
                if not str(b.get('p_img','')).startswith('data:image/jpeg;base64,') or len(b['p_img'])>700000:return self.out(400,{'message':'foto invalida'})
                T['fotos'][b['p_k']+'|'+b['p_id']]={'k':b['p_k'],'id':b['p_id'],'owner':r['owner'],'d':b['p_d'],'pose':b['p_pose'],'img':b['p_img']};return self.out(200,True)
            if op=='del':T['fotos'].pop(b['p_k']+'|'+b['p_id'],None);return self.out(200,True)
        if not self.user():return self.out(401,{'message':'jwt'})
        t=u.path.split('/')[-1];rows=b if isinstance(b,list) else [b]
        for r in rows:
            key=(r['owner'],r['id']) if t=='docs' else r['k']
            T[t][key]=r
        return self.out(201)
    def do_GET(self):
        u=urlparse(self.path);q=parse_qs(u.query)
        if u.path.startswith('/storage/v1/object/public/midia/'):
            d=MED.get(u.path.split('/midia/',1)[1])
            if not d:return self.out(404,{})
            self.send_response(200);self.cors();self.send_header('Content-Type',d[1]);self.send_header('Content-Length',str(len(d[0])));self.end_headers();self.wfile.write(d[0]);return
        if u.path=='/state':return self.out(200,{t:list(map(str,T[t].keys())) for t in T}|{'prog_c':{k:v['c'][:12] for k,v in T['prog'].items()}})
        if not self.user():return self.out(401,{'message':'jwt'})
        t=u.path.split('/')[-1];f=eqs(q);sel=q.get('select',['*'])[0].split(',')
        if t=='erros':return self.out(200,[{k:r.get(k) for k in sel} for r in sorted(T['erros'].values(),key=lambda r:-r['id'])])
        rs=[r for r in T[t].values() if all(str(r.get(k))==unquote(v) for k,v in f.items())]
        return self.out(200,[{k:r.get(k) for k in sel} if sel!=['*'] else r for r in rs])
    def do_DELETE(self):
        u=urlparse(self.path);q=parse_qs(u.query)
        if not self.user():return self.out(401,{'message':'jwt'})
        t=u.path.split('/')[-1];f=eqs(q)
        if t=='erros':T['erros'].clear();return self.out(204)
        for key,r in list(T[t].items()):
            if all(str(r.get(k))==unquote(v) for k,v in f.items()):del T[t][key]
        return self.out(204)
ThreadingHTTPServer(('0.0.0.0',8766),H).serve_forever()
