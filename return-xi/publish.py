import pathlib,hashlib,json,os,subprocess,urllib.request,concurrent.futures
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True);site=R/'_site';site.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
P=json.loads((R/'_previous_public/publication-lock.json').read_text())
assert P['release']['publisher']=='029c16fa8fb2ff4add329f35115ac7cbe3b414f2'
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
raw=(R/'_xi_candidate/index.html').read_bytes()
receipt=json.loads((R/'_xi_evidence/XI-build.json').read_text())
assert len(raw)==18609937 and sha(raw)==receipt['candidate_sha256']=='cf6e778c23c99fb361a8dac6b6d9c2469fae7dbd8ab2e9ea9084950d00f1927e'
assert receipt['base_sha256']=='92636a387f6d96b1d8dcbd6ddb96a8ab8b77da008f8557dfac531aec80c4d19c'
assert json.loads((R/'_xi_evidence/XI-browser.json').read_text())['pass']
dest=site/'preview/return-xi';dest.mkdir();(dest/'index.html').write_bytes(raw)
receipt.update(candidate_commit='b79b6da7162e99673bd94262c108df781c383bc8',candidate_ci=49480249724,artifact_id=16850852697,visual_review='accepted for normal play distance; stylized crows and subtle incense remain')
(dest/'credits.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
hub=site/'preview/index.html';h=hub.read_text();assert h.count('</main>')==1 and 'return-xi/' not in h
hub.write_text(h.replace('</main>','<a id="return-xi-preview" href="return-xi/"><strong>万物通灵 · RETURN XI · 万物归真</strong><span>月夜鸦群、山岚、古龛香烟 · 独立试玩</span></a></main>'))
release=dict(P['release']);release.update(publisher=os.environ['GITHUB_SHA'],previous_publisher=P['release']['publisher'],return_xi='living-mountains-final-iv',return_xi_sha256=sha(raw),return_xi_candidate=receipt['candidate_commit'])
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)-set(prior)=={'preview/return-xi/index.html','preview/return-xi/credits.json'}
assert not set(prior)-set(files)
assert {k for k in prior if files[k]!=prior[k]}=={'preview/index.html','preview/release.json'}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:v for k,v in prior.items() if files[k]==v}},indent=2))
(E/'XI-adoption.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
print(json.dumps(receipt,ensure_ascii=False))
