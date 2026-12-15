import pathlib,hashlib,json,os,subprocess,urllib.request,concurrent.futures
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True);site=R/'_site';site.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
P=json.loads((R/'_previous_public/publication-lock.json').read_text())
assert P['release']['publisher']=='4597a7758a5fca2f9d691440696fbbf7daf9e09f'
assert json.loads((R/'_previous_public/public-after.json').read_text())['pass']
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
prior=P['files']
def restore(item):
 n,h=item
 assert not pathlib.PurePosixPath(n).is_absolute() and '..' not in pathlib.PurePosixPath(n).parts
 if n.endswith('.nojekyll') and h==sha(b''):data=b''
 else:
  with urllib.request.urlopen('https://frica01.github.io/zhiguai/'+n,timeout=25) as res:data=res.read()
 assert sha(data)==h,n
 dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(restore,prior.items()))
(E/'previous-publication-lock.json').write_text(json.dumps(P))
raw=(R/'_xii_candidate/index.html').read_bytes()
receipt=json.loads((R/'_xii_evidence/XII-build.json').read_text())
assert len(raw)==18610777 and sha(raw)==receipt['candidate_sha256']=='0e6a7e7fba0c38f483a39a08f3a60087603bb91e4a5260677676235231e5aae9'
assert receipt['base_sha256']=='cf6e778c23c99fb361a8dac6b6d9c2469fae7dbd8ab2e9ea9084950d00f1927e'
audio=json.loads((R/'_xii_evidence/XII-audio.json').read_text())
assert audio['pass'] and all(audio['checks'].values()) and audio['candidate_sha256']==sha(raw)
dest=site/'preview/return-xii';dest.mkdir();(dest/'index.html').write_bytes(raw)
receipt.update(candidate_commit='ee92fa5ca4e963c3806e5b8693fb98af23a6b933',candidate_ci=49498789621,artifact_id=16857529827,audio_review='ten technical audio gates passed; human listening and physical mobile background pending')
(dest/'credits.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
hub=site/'preview/index.html';h=hub.read_text();assert h.count('</main>')==1 and 'return-xii/' not in h
hub.write_text(h.replace('</main>','<a id="return-xii-preview" href="return-xii/"><strong>身临其境 · RETURN XII FINAL</strong><span>山野声景、义庄混音与空间定位 · 独立试玩</span></a></main>'))
release=dict(P['release']);release.update(publisher=os.environ['GITHUB_SHA'],previous_publisher=P['release']['publisher'],return_xii='soundscape-final',return_xii_sha256=sha(raw),return_xiii_candidate=receipt['candidate_commit'])
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)-set(prior)=={'preview/return-xii/index.html','preview/return-xii/credits.json'}
assert not set(prior)-set(files)
assert {k for k in prior if files[k]!=prior[k]}=={'preview/index.html','preview/release.json'}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:v for k,v in prior.items() if files[k]==v}},indent=2))
(E/'XII-adoption.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
print(json.dumps(receipt,ensure_ascii=False))
