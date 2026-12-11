import pathlib,hashlib,sys,json,re
from importlib import import_module
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
kind=sys.argv[1];assert kind in ('horse','rider','gaze','grave')
sha=lambda b:hashlib.sha256(b).hexdigest()
A=pathlib.Path('_accepted')
if kind=='grave':
 raw=(A/'G.html').read_bytes()
 assert sha(raw)=='2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207'
else:
 raw=pathlib.Path('_art/candidate.html').read_bytes()
 art=json.loads(pathlib.Path('_art/build.json').read_text());report=json.loads(pathlib.Path('_art/report.json').read_text())
 assert art['base']=='2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207' and art['candidate']==sha(raw) and report['pass'] and not report['errors'] and report['forward_dot']>.999
def replace(s,a,b):
 assert s.count(a)==1,(a[:90],s.count(a))
 return s.replace(a,b,1)
s=raw.decode()
if kind in ('horse','rider'):s=import_module('motion').patch(s,replace,kind=='rider')
elif kind=='gaze':s=import_module('gaze').patch(s,replace)
else:s=import_module('grave').patch(s,replace)
out=s.encode();assert out!=raw
(E/'baseline.html').write_bytes(raw);(E/'candidate.html').write_bytes(out)
sw=(A/'site/preview/night-road/sw.js').read_bytes()
assert sha(sw)=='6b4864621c20e3b2b24ba8dd019a7a38df8edcb8c67bf2a6de19f09e5a2f555c'
(E/'sw.js').write_bytes(sw.replace(b'2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207',sha(out).encode()))
scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',s,re.I);assert len(scripts)==2
(E/'syntax.js').write_text(scripts[-1])
(E/'build.json').write_text(json.dumps({'track':kind,'base':sha(raw),'candidate':sha(out),'worker':sha((E/'sw.js').read_bytes())},indent=2))
