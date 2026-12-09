from pathlib import Path
import hashlib,json,shutil
from derive_folk import make_folk
root=Path(__file__).resolve().parent.parent
out=root/'rebirth-dist';out.mkdir(exist_ok=True);(out/'assets').mkdir(exist_ok=True)
parts=sorted((root/'vendor/babylon').glob('part-*.txt'))
assert [p.name for p in parts]==[f'part-{i:03}.txt' for i in range(23)]
b=b''.join(p.read_bytes() for p in parts)
assert hashlib.sha256(b).hexdigest()=='d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c'
(out/'assets/babylon.js').write_bytes(b)
for n in ['index.html','village.js','ART-CONTRACT.md','README.md']:shutil.copy2(root/'rebirth'/n,out/n)
e=root/'rebirth-evidence';e.mkdir(exist_ok=True)
(out/'village.js').write_text(make_folk(root,out,e)+(out/'village.js').read_text())
html=(out/'index.html').read_text()
# Standalone offline HTML (engine and art source, no service worker).
html=html.replace('<script src="assets/babylon.js"></script>','<script>'+b.decode().replace('</script','<\\/script')+'</script>').replace('<script src="village.js"></script>','<script>'+(out/'village.js').read_text().replace('</script','<\\/script')+'</script>')
(root/'REBIRTH-I-PLAYABLE.html').write_text(html)
e=root/'rebirth-evidence';e.mkdir(exist_ok=True)
(e/'build.json').write_text(json.dumps({'files':{str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()},'standalone_sha256':hashlib.sha256((root/'REBIRTH-I-PLAYABLE.html').read_bytes()).hexdigest()},indent=2))
