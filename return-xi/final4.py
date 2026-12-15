import pathlib,hashlib,json,re,gzip,base64,subprocess
R=pathlib.Path.cwd(); E=R/'preview-evidence'; E.mkdir(exist_ok=True)
raw=(R/'_xi_original/index.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
receipt=json.loads((R/'_xi_evidence/XI-build.json').read_text())
assert len(raw)==18609761 and sha(raw)==receipt['candidate_sha256']
assert json.loads((R/'_xi_evidence/XI-browser.json').read_text())['pass']
s=raw.decode(); m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
scene=gzip.decompress(base64.b64decode(m[3][2])).decode()
game=gzip.decompress(base64.b64decode(m[4][2])).decode()
changes=[]
def rep(a,b):
 global scene
 assert scene.count(a)==1,(a,scene.count(a))
 scene=scene.replace(a,b);changes.append(a)
# No new mesh or simulation: make the existing dark silhouette readable under moonlight.
rep("const xiOrganic=!new URLSearchParams(location.search).has('final2');","const xiOrganic=!new URLSearchParams(location.search).has('final2');const xiIV=!new URLSearchParams(location.search).has('final3');")
rep("function organicWing(h,s){const core=","function organicWing(h,s){if(xiIV){h.scale.x=1.12;h.scale.z=1.09;}const core=")
rep("function organicCrow(o){o.add(new T.Mesh(crowSurface,plumage));","function organicCrow(o){if(xiIV){plumage.color.set('#25313e');featherMat.color.set('#344252');plumage.roughness=.78;featherMat.roughness=.85;}o.add(new T.Mesh(crowSurface,plumage));")
# Smoke visibility is improved without adding particles or affecting the environment lighting.
rep("Math.round(110*Math.max(0,1-r)**1.7*n)","Math.round((new URLSearchParams(location.search).has('final3')?110:210)*Math.max(0,1-r)**(new URLSearchParams(location.search).has('final3')?1.7:1.25)*n)")
rep("o.material.opacity=(old?.50:.90)*(1-u)*level;","o.material.opacity=(old?.50:new URLSearchParams(location.search).has('final3')?.90:1.0)*(1-u)*level;")
rep("old?.11+u*.18:.045+u*.19,old?.15+u*.17:.08+u*.25","old?.11+u*.18:(new URLSearchParams(location.search).has('final3')?.045+u*.19:.075+u*.23),old?.15+u*.17:(new URLSearchParams(location.search).has('final3')?.08+u*.25:.12+u*.28)")
p=E/'scene-check.js';p.write_text(scene);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
enc=base64.b64encode(gzip.compress(scene.encode(),compresslevel=6,mtime=0)).decode()
s=s[:m[3].start(2)]+enc+s[m[3].end(2):]
out=R/'_site/preview/return-xi';out.mkdir(parents=True,exist_ok=True);(out/'index.html').write_text(s)
(E/'XI-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'controller_sha256':sha(game.encode()),'changes':changes,'scope':'existing crow silhouette and smoke visibility only'},ensure_ascii=False,indent=2))
