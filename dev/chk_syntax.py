# confere a sintaxe de todos os <script> dos dois apps; sai 1 se houver erro
import re,subprocess,sys,tempfile
bad=0
for f in sys.argv[1:]:
    s=open(f).read()
    for i,m in enumerate(re.finditer(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>',s,re.S)):
        js=m.group(1)
        if not js.strip() or 'application/ld+json' in m.group(0): continue
        t=tempfile.NamedTemporaryFile('w',suffix='.js',delete=False);t.write(js);t.close()
        r=subprocess.run(['node','--check',t.name],capture_output=True,text=True)
        if r.returncode: bad=1;print(f'{f} script {i}:',r.stderr.strip().splitlines()[-1] if r.stderr else '')
sys.exit(bad)
