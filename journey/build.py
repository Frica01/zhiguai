"""Independent two-chapter bundle; never overwrite the frozen I release."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
from acquire_atmos import make_atmos
root=Path(__file__).resolve().parent.parent
subprocess.run([sys.executable,str(root/'rebirth/build.py')],check=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
first=(root/'REBIRTH-I-PLAYABLE.html').read_text()
assert sha(first.encode())=='631251bc02ba88b9d39803efe6c25350c6bb2fa988aef6a3d897659117113b64','first chapter exact build drift'
engine=(root/'rebirth-dist/assets/babylon.js').read_text()
assert sha(engine.encode())=='d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c'
# The exact independent chapter I stays on disk. Only the derived journey copy gets a bridge.
old="const qa=new URLSearchParams(location.search).has('qa');"
assert first.count(old)==1
first=first.replace(old,"const qa=window.__journeyQA===true||new URLSearchParams(location.search).has('qa');")
bridge=Path(root/'journey/village-bridge.js').read_text()
first=first.replace('</head>','<script>window.__journeyQA=parent.__journeyQA===true;</script></head>',1)
first=first.replace('</body>','<script>'+bridge.replace('</script','<\\/script')+'</script></body>',1)
second=(root/'journey/market.html').read_text()
atmos,source_receipt=make_atmos(root)
market='const ATMOS_ART='+json.dumps(atmos,separators=(',',':'))+';\n'+(root/'journey/market.js').read_text()
second=second.replace('</head>','<script>window.__journeyQA=parent.__journeyQA===true;</script></head>',1)
second=second.replace('<script src="assets/babylon.js"></script>','<script>'+engine.replace('</script','<\\/script')+'</script>').replace('<script src="market.js"></script>','<script>'+market.replace('</script','<\\/script')+'</script>')
# JSON escaping protects inline script from closing markup in either nested document.
encode=lambda x:json.dumps(x,ensure_ascii=True).replace('<','\\u003c')
out=root/'journey-dist';out.mkdir(exist_ok=True)
wrapper=(root/'journey/shell.html').read_text().replace('__VERSION__',os.environ.get('GITHUB_SHA','local')[:12]).replace('__VILLAGE_JSON__',encode(first)).replace('__MARKET_JSON__',encode(second))
(out/'index.html').write_text(wrapper,encoding='utf-8')
# Recover embedded payloads to prove the wrapper has not corrupted engine identifiers or bytes.
import re
match=re.search(r'const VILLAGE=(.*?),MARKET=(.*?);window\.__journeyQA=',wrapper,re.S)
assert match and json.loads(match.group(1))==first and json.loads(match.group(2))==second
assert '__VERSION__' in engine and engine.replace('</script','<\\/script') in first and engine.replace('</script','<\\/script') in second
(out/'village-original.html').write_bytes((root/'REBIRTH-I-PLAYABLE.html').read_bytes())
(out/'.nojekyll').touch()
(out/'ASSET-SOURCES.json').write_text(json.dumps(source_receipt,ensure_ascii=False,indent=2))
manifest={'candidate':os.environ.get('GITHUB_SHA','local'),'base':'2c47bfd91fc077d49d2360d886e643818b6287af','channel':'preview-candidate','public_release':False,'files':{p.name:sha(p.read_bytes()) for p in sorted(out.iterdir()) if p.is_file() and p.name!='version.json'}}
(out/'version.json').write_text(json.dumps(manifest,indent=2))
e=root/'journey-evidence';e.mkdir(exist_ok=True)
(e/'build.json').write_text(json.dumps(manifest,indent=2))
