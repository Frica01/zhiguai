import pathlib,hashlib,json,re,gzip,base64,urllib.request,subprocess
R=pathlib.Path.cwd(); E=R/'preview-evidence'; E.mkdir(exist_ok=True)
P=json.loads((R/'_previous_public/publication-lock.json').read_text())
assert P['release']['publisher']=='029c16fa8fb2ff4add329f35115ac7cbe3b414f2'
assert json.loads((R/'_previous_public/public-after.json').read_text())['pass']
key='preview/return-x/index.html'
sha=lambda b:hashlib.sha256(b).hexdigest()
with urllib.request.urlopen('https://frica01.github.io/zhiguai/'+key,timeout=45) as r: raw=r.read()
assert sha(raw)==P['files'][key]
s=raw.decode(); m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
scene=gzip.decompress(base64.b64decode(m[3][2])).decode()
game=gzip.decompress(base64.b64decode(m[4][2])).decode()
assert 'window.hallEvidence={' in game
runtime=(R/'return-xi/runtime.js').read_text()
# install after Three.js is available and before scene construction
scene=runtime+'\n'+scene
for n,code in [('scene',scene),('controller',game)]:
 p=E/(n+'.js');p.write_text(code);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
enc=base64.b64encode(gzip.compress(scene.encode(),compresslevel=6,mtime=0)).decode()
s=s[:m[3].start(2)]+enc+s[m[3].end(2):]
s=s.replace('山水入魂','万物通灵').replace('RETURN X<br>','RETURN XI<br>')
out=R/'_site/preview/return-xi';out.mkdir(parents=True,exist_ok=True)
(out/'index.html').write_text(s)
(E/'XI-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'engine':'Three.js R180','fauna':'original provisional geometry, mature asset not recovered','scope':'outdoor only; original controller unchanged'},ensure_ascii=False,indent=2))
