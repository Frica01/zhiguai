import pathlib,hashlib,json,sys,re
from importlib import import_module
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
kind=sys.argv[1];assert kind in ('girl','rider')
A=pathlib.Path('_'+kind);raw=(A/'candidate.html').read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
expected={'girl':'c3bd0cda25a85495325783206b7ed0d74fd610f1c19d68b70625054473d85e64','rider':'f55e5089bdb146201ecb46ca8b12acd3ccffdb47357b3c0e9d9c8d416c12c9ce'}[kind]
assert sha(raw)==expected
b=json.loads((A/'build.json').read_text());r=json.loads((A/'report.json').read_text());assert b['candidate']==expected and r['pass'] and not r['errors']
def replace(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a))
 return s.replace(a,b,1)
s=import_module(kind).patch(raw.decode(),replace)
(E/'baseline.html').write_bytes(raw);(E/'candidate.html').write_text(s)
scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',s,re.I);assert len(scripts)==2
(E/'syntax.js').write_text(scripts[-1])
(E/'build.json').write_text(json.dumps({'track':kind,'base':expected,'candidate':sha(s.encode())},indent=2))
