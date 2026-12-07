s=open('/home/claude/al/app-aluno.src.html',encoding='utf-8').read()
s=s.replace('__LOGO__',open('/home/claude/al/logo.b64').read())
open('/mnt/user-data/outputs/app-aluno.html','w',encoding='utf-8').write(s)
print(len(s))
