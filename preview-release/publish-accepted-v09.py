import hashlib,json,pathlib,tarfile,subprocess,os,shutil
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_accepted_evidence');P=json.loads((R/'publication-lock.json').read_text())
assert P['release']['publisher']=='e4c6fbb81abce2721ee428f837fe39648ee9d8c0'
assert P['night_road_sha256']=='1db9abe7906307991ab51f89ffcd7b024fedac5a3128cda49586dd7e706e163b'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
reg=json.loads((R/'runtime-regression.json').read_text());assert len(reg['rows'])==20 and all(x['pass'] for x in reg['rows']) and not reg['errors']
assert len(reg['audio'][-1]['events'])==3 and all(x['audio'] for x in reg['audio'][-1]['events'])
before=json.loads((R/'public-before.json').read_text());assert before['pass'] and len(before['attempts'][-1]['rows'])==27 and all(x['pass'] for x in before['attempts'][-1]['rows'])
site=pathlib.Path('_site');site.mkdir(exist_ok=True);actual={}
with tarfile.open('_accepted_site/staged-site.tar') as t:
 for m in t:
  if m.isdir():continue
  n=m.name.removeprefix('./');assert m.isfile() and n in P['files'] and n not in actual
  data=t.extractfile(m).read();actual[n]=hashlib.sha256(data).hexdigest();assert actual[n]==P['files'][n]
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
assert actual==P['files'] and len(actual)==24
for name in ['previous-publication-lock.json','runtime-regression.json','runtime-regression.png','accepted-candidate.json']:shutil.copyfile(R/name,E/name)
P['release']['publisher']=os.environ['GITHUB_SHA'];P['release']['runtime_ci']=48586017644
(E/'publication-lock.json').write_text(json.dumps(P))
