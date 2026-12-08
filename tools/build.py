from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent.parent
lock=json.loads((root/'asset-lock.json').read_text())
parts=sorted((root/'vendor/babylon').glob('part-*.txt'))
assert [p.name for p in parts]==[f'part-{i:03}.txt' for i in range(23)], 'engine parts incomplete'
engine=b''.join(p.read_bytes() for p in parts)
assert len(engine)==8963369
name='assets/babylon-9.38.1.d7d3bb93f01d.js'
assert hashlib.sha256(engine).hexdigest()==lock[name]
(root/'docs'/name).write_bytes(engine)
restore=root/'restored';restore.mkdir(exist_ok=True)
for title,expected in [('i','a6da3919a011c773a15453e411d521d09b7076e237bb27b1becadd47031b889d'),('ii','80839ef81aa8ebc893ec887c7db0d0c746d15ac9b0352987e86d74548dd7f619')]:
 template=(root/'baselines'/f'playable-{title}.html.template').read_bytes()
 assert template.count(b'__ZHIGUAI_ENGINE__')==1
 restored=template.replace(b'__ZHIGUAI_ENGINE__',engine)
 assert hashlib.sha256(restored).hexdigest()==expected, title
 (restore/f'PLAYABLE-{title.upper()}.html').write_bytes(restored)
for name,expected in lock.items():
 assert hashlib.sha256((root/'docs'/name).read_bytes()).hexdigest()==expected,name
for file,expected in [('index.html','429651f81da037a838d7129224d1f11aed22bb4c'),('sw.js','3cf5fd44c5551c5f0b2182b13e6d97eee7d3e6ac'),('manifest.json','90d7938a609ceffab5297e66344395dec0381dba')]:
 data=(root/'docs'/file).read_bytes()
 assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==expected,file
(root/'evidence').mkdir(exist_ok=True)
(root/'evidence'/'integrity.json').write_text(json.dumps({'engine_parts':23,'runtime_assets':lock,'baselines':['PLAYABLE I','PLAYABLE II'],'result':'original baselines and current locked runtime hashes matched'},indent=2))
print('Exact original Babylon engine and PLAYABLE I/II; current locked runtime and page files verified.')
