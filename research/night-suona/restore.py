import pathlib,hashlib,json,base64,re,zipfile
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);P=pathlib.Path('_old');B=pathlib.Path('_base')
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(P/'G.html').read_bytes();base=(B/'G.html').read_bytes();sw=(P/'site/preview/night-road/sw.js').read_bytes()
assert sha(raw)=='89a4551f7581210ad4d479e97dd760df950083798512d41c776a4d5a6d4d35b9' and sha(base)=='1cf925e875526cd55abac05f8a21515afee076287f353d5c0dfa0bfbc87b6cd9' and sha(sw)=='5274bc42f27d3b0340437c36428e72cda2dbb052c161dde5ee7881517b703325'
assert (P/'site/preview/night-road/index.html').read_bytes()==raw
assert sha(base64.b64decode(re.search(rb"const scoreBytes='([^']+)'",raw)[1]))=='5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953'
# Explicit scene refresh on restart even while AudioContext.resume is pending.
a=b'restBefore=null;setPause(false);tick(0)};';b=b'restBefore=null;setPause(false);tick(0);syncNightScore(true)};'
assert raw.count(a)==1
raw=raw.replace(a,b);assert sha(raw)=='a1296379de2be09f53ba9bc85c228faf048d4a4a5ef75cd075f3000f42d23416'
sw=sw.replace(b'89a4551f7581210ad4d479e97dd760df950083798512d41c776a4d5a6d4d35b9',sha(raw).encode());assert sha(sw)=='161877ff1570c2529604c870e9c87ee40de0d330b4fa30939f7bb1bff17a0dd8'
lock=json.loads((P/'build.json').read_text());lock.update(C=sha(raw),G=sha(raw),sw=sha(sw),previous='89a4551f7581210ad4d479e97dd760df950083798512d41c776a4d5a6d4d35b9')
(E/'baseline.html').write_bytes(base);(E/'G.html').write_bytes(raw);(E/'build.json').write_text(json.dumps(lock,indent=2))
scripts=re.findall(rb'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',raw,re.I);assert len(scripts)==2
(E/'syntax.js').write_bytes(scripts[-1])
for root in ('live','site'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(raw);(d/'sw.js').write_bytes(sw)
