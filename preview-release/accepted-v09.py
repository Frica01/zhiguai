import hashlib,json,pathlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
src=pathlib.Path('_accepted_evidence');lock=json.loads((src/'publication-lock.json').read_text())
assert lock['release']['publisher']=='e4c6fbb81abce2721ee428f837fe39648ee9d8c0'
assert lock['night_road_sha256']=='1db9abe7906307991ab51f89ffcd7b024fedac5a3128cda49586dd7e706e163b'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==lock['release']['stable']
sha=lambda data:hashlib.sha256(data).hexdigest()
base=(src/'baseline-v08.html').read_bytes()
assert sha(base)=='9f20130d9c3fe90892eb6727382c9722ae13c9cd35828a6f14ccc608d3db7b2b'
old=json.loads((src/'previous-publication-lock.json').read_text());old['files']['preview/night-road/index.html']=sha(base)
assert len(old['files'])==24
assert all(lock['files'][k]==v for k,v in old['files'].items() if k!='preview/night-road/index.html')
aba=json.loads((src/'v09-aba.json').read_text())
assert aba['pass'] and len(aba['reports'])==3 and sum(len(y) for x in aba['reports'] for y in x['frames'])==144
assert len(list(src.glob('*.png')))==72
site=pathlib.Path('_site');site.mkdir(exist_ok=True);actual={}
with tarfile.open('_accepted_site/staged-site.tar') as t:
 for m in t:
  if m.isdir():continue
  name=m.name.removeprefix('./')
  assert m.isfile() and name in lock['files'] and name not in actual
  data=t.extractfile(m).read();actual[name]=sha(data);assert actual[name]==lock['files'][name],name
  dst=site/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
assert actual==lock['files'] and len(actual)==24
(E/'previous-publication-lock.json').write_text(json.dumps(old))
(E/'publication-lock.json').write_text(json.dumps(lock))
(E/'accepted-candidate.json').write_text(json.dumps({'candidate':'e4c6fbb81abce2721ee428f837fe39648ee9d8c0','ci':48572713670,'accepted_files':actual,'samples':144,'screenshots':72}))
