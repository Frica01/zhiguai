import hashlib,json,pathlib,tarfile,subprocess,os,shutil,base64,re
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_public_v10');P=json.loads((R/'publication-lock.json').read_text())
assert P['release']['publisher']=='840ff515863ad8b0b503ba41651970aceba00151'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
after=json.loads((R/'public-after.json').read_text());assert after['pass'] and len(after['attempts'][-1]['rows'])==27 and all(x['pass'] for x in after['attempts'][-1]['rows'])
sha=lambda data:hashlib.sha256(data).hexdigest()
site=pathlib.Path('_site');site.mkdir(exist_ok=True);actual={}
with tarfile.open('_site_v10/artifact.tar') as t:
 for m in t:
  if m.isdir():continue
  n=m.name.removeprefix('./');assert m.isfile() and n in P['files'] and n not in actual
  data=t.extractfile(m).read();actual[n]=sha(data);assert actual[n]==P['files'][n]
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
for n,h in P['files'].items():
 if n not in actual:
  assert n.endswith('.nojekyll') and h==sha(b'')
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b'');actual[n]=h
assert actual==P['files'] and len(actual)==24
target=site/'preview/night-road/index.html';assert sha(target.read_bytes())==P['night_road_sha256']
(E/'previous-publication-lock.json').write_text(json.dumps(P))
visual=pathlib.Path('_visual');reg=json.loads((visual/'runtime-regression.json').read_text())
assert len(reg['rows'])==57 and all(x['pass'] for x in reg['rows']) and not reg['errors']
assert len(reg['integration'])==14 and all(x['p']['triangles']==133374 for x in reg['integration'])
shutil.copyfile(visual/'runtime-regression.json',E/'accepted-visual-regression.json')
audio=pathlib.Path('_crow');receipt=json.loads(next(audio.rglob('crow-source.json')).read_text())
pcm=next(audio.rglob('crow-candidate.s16')).read_bytes();original=next(audio.rglob('crow-original.ogg')).read_bytes()
assert len(pcm)==144000 and sha(pcm)==receipt['derived_sha256']
assert hashlib.sha1(original).hexdigest()==receipt['sha1']=='cfaba8f53c0ac397cf96a9ea5de1695b836fa7a3'
assert receipt['license']=='https://creativecommons.org/licenses/by-sa/2.5/' and receipt['author']=='Zeimusu'
sound_reg=json.loads(next(audio.rglob('comparison.json')).read_text())
assert not sound_reg['errors'] and sound_reg['pcm_lengths']['A']==[34800,17280] and sound_reg['pcm_lengths']['B']==[72000,17280]
assert len([r for r in sound_reg['rows'] if 'runtime_audio' in r])==2
for r in sound_reg['rows']:
 if 'runtime_audio' in r:assert all(any(e['kind']==k and e['audio'] for e in r['runtime_audio']) for k in ['crow','bat'])
(E/'crow-source.json').write_text(json.dumps(receipt,indent=2));(E/'crow-candidate.s16').write_bytes(pcm)
work=pathlib.Path('preview-release/night-road')
shutil.copyfile(site/'assets/babylon-9.38.1.d7d3bb93f01d.js',work/'babylon.js')
(work/'crow-candidate.s16').write_bytes(pcm)
subprocess.run(['node','patch-v11-integration.cjs'],cwd=work,check=True)
old=(work/'standalone.html').read_bytes();assert old==(visual/'integrated.html').read_bytes()
oldjs=(work/'game.js').read_bytes();pathlib.Path('_visual-baseline.html').write_bytes(old)
subprocess.run(['node','patch-v11-release.cjs'],cwd=work,check=True)
subprocess.run(['node','--check','game.js'],cwd=work,check=True)
new=(work/'standalone.html').read_bytes();newjs=(work/'game.js').read_bytes()
# Exactly one insertion in the PCM function, and one attribution HTML insertion.
anchor=b'function pcm(kind,rate){';pos=newjs.index(anchor)+len(anchor);end=newjs.index(b'let n=',pos)
insert=newjs[pos:end];assert insert.startswith(b"if(kind==='crow')") and base64.b64encode(pcm) in insert
assert newjs[:pos]+newjs[end:]==oldjs
credit=re.search(rb'<div style="position:absolute;bottom:4px;left:4px;font-size:10px;color:#aaa;pointer-events:none">Crow recording: Zeimusu[^<]+</div>',new)
assert credit and b'CC BY-SA 2.5' in credit.group()
assert new.replace(credit.group(),b'',1).replace(newjs,oldjs,1)==old
target.write_bytes(new)
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()}
assert set(files)==set(actual) and sum(files[k]!=v for k,v in actual.items())==1 and files['preview/night-road/index.html']!=actual['preview/night-road/index.html']
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'night_road':'V0.11','previous_publisher':P['release']['publisher'],'visual_ci':48604927578,'crow_ci':48603917146,'crow_pcm_sha256':sha(pcm),'night_road_sha256':files['preview/night-road/index.html']}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':files['preview/night-road/index.html']},indent=2))
print(json.dumps({'accepted_visual_gates':57,'preserved_files':23,'changed_files':1,'audio_insertion_bytes':len(insert),'sha256':release['night_road_sha256']}))
