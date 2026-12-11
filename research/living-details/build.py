import pathlib,hashlib,sys,json,re
from importlib import import_module
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
kind=sys.argv[1];assert kind in ('art','grave','coffin')
raw=pathlib.Path('_accepted/G.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207'
def replace(s,a,b):
 assert s.count(a)==1,(a[:90],s.count(a))
 return s.replace(a,b,1)
s=raw.decode()
s=import_module(kind).patch(s,replace)
out=s.encode();assert out!=raw
(E/'baseline.html').write_bytes(raw);(E/'candidate.html').write_bytes(out)
sw=pathlib.Path('_accepted/site/preview/night-road/sw.js').read_bytes()
assert sha(sw)=='6b4864621c20e3b2b24ba8dd019a7a38df8edcb8c67bf2a6de19f09e5a2f555c'
(E/'sw.js').write_bytes(sw.replace(sha(raw).encode(),sha(out).encode()))
for n in ('baseline','candidate'):
 scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',(E/(n+'.html')).read_text(),re.I)
 assert len(scripts)==2
 if n=='candidate':(E/'syntax.js').write_text(scripts[-1])
(E/'build.json').write_text(json.dumps({'track':kind,'base':sha(raw),'candidate':sha(out),'worker':sha((E/'sw.js').read_bytes())},indent=2))
