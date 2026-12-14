from pathlib import Path
import hashlib,sys,re,subprocess,json
src=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(src).hexdigest()=='7c660672420f21659decd6ab81e394a19d7cacf0d85047eae5df8affa27ef000'
s=src.decode();original=s
old="lathe('gold',0,1.13,1.99,[[0,.14],[.05,.19],[.16,.24],[.27,.25],[.29,.20],[.25,.18]],24);"
new="""// VII: original game-scale interpretation of Met 2024.553.22 (not a scan).
materials.bronzeVII={c:'#886247',r:.54,m:.76,k:'metal',coat:.08};
lathe('bronzeVII',0,1.125,1.99,[[.045,0],[.045,.095],[.056,.152],[.080,.194],[.112,.224],[.150,.237],[.182,.239],[.211,.232],[.236,.215],[.255,.200],[.275,.203],[.288,.208],[.296,.202],[.295,.185],[.282,.177],[.257,.178],[.227,.187],[.174,.193],[.122,.167],[.100,.105],[.100,0]],32);
for(let j=0;j<3;j++){const a=-Math.PI/2+j*TAU/3;lathe('bronzeVII',.141*Math.cos(a),1.125,1.99+.141*Math.sin(a),[[0,0],[0,.028],[.012,.034],[.038,.038],[.070,.041],[.092,.046],[.096,0]],12);}
for(let side of [-1,1]){const pts=[],ns=[],uv=[],ix=[],steps=16,sides=8;for(let j=0;j<=steps;j++){const a=j/steps*Math.PI,center=[side*(.184+.037*Math.sin(a)),1.125+.267+.091*Math.sin(a),1.99-.093*Math.cos(a)],t=unit([side*.037*Math.cos(a),.091*Math.cos(a),.093*Math.sin(a)]),n=unit(cross(t,[0,1,0])),v=unit(cross(t,n));for(let k=0;k<=sides;k++){const b=k/sides*TAU,N=add(mul(n,Math.cos(b)),mul(v,Math.sin(b))),rr=.019+.003*Math.sin(a);pts.push(add(center,mul(N,rr)));ns.push(N);uv.push([j/steps,k/sides]);}}for(let j=0;j<steps;j++)for(let k=0;k<sides;k++){const a=j*(sides+1)+k,b=a+sides+1;ix.push(a,b,b+1,a,b+1,a+1);}put(batch('bronzeVII',true),pts,ns,uv,ix);}
"""
assert s.count(old)==1;s=s.replace(old,new,1)
s=s.replace('万物有质','虚实相生').replace('GRAPHICS REVOLUTION VI<br>旧木 · 黑漆 · 白纸 · 青砖','GRAPHICS REVOLUTION VII<br>铜炉 · 古物 · 义庄')
out=Path(sys.argv[2]);out.write_bytes(s.encode());assert hashlib.sha256(out.read_bytes()).hexdigest()=='18782cfebe848765b89b00557c29dc521dc234385c10b2ff7334c85ea77b12d7'
a,b=[re.findall(r'<script>(.*?)</script>',q,re.S) for q in (original,s)]
assert len(a)==len(b)==6 and a[1]==b[1] and a[3]==b[3] and a[4]==b[4]
for i,x in enumerate(b):
 p=out.parent/f'.check-{i}.js';p.write_text(x);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
def get(code):
 p=out.parent/'.mesh.cjs';p.write_text('global.window=global;'+code+'\nconsole.log(JSON.stringify(Hall.batches));');v=json.loads(subprocess.check_output(['node',str(p)]));p.unlink();return {q['mat']+'|'+str(q['cast']):q for q in v}
oldb,newb=get(a[2]),get(b[2]);assert set(newb)-set(oldb)=={'bronzeVII|True'} and not set(oldb)-set(newb)
changed=[k for k in oldb if oldb[k]!=newb[k]];assert changed==['gold|True'],changed
tri=lambda d:sum(len(q['i'])//3 for q in d.values());assert tri(oldb)==27640 and tri(newb)==29488
bronze=newb['bronzeVII|True'];assert min(bronze['p'][1::3])>=1.125-1e-8
report={'source_sha256':hashlib.sha256(src).hexdigest(),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size,'triangles':tri(newb),'baseline_triangles':tri(oldb),'new_censer_triangles':len(bronze['i'])//3,'old_censer_triangles':tri(oldb)-tri(newb)+len(bronze['i'])//3,'unchanged_batches':len(oldb)-len(changed),'new_batches':len(newb),'changed_batches':changed,'reference':{'url':'https://www.metmuseum.org/art/collection/search/913870','accession':'2024.553.22','culture':'China or Japan','period':'15th century, Xuande period per catalog','medium':'bronze','image_rights':'Public Domain (museum record)','source_image_downloaded':False,'method':'visual reference, original procedural mesh; not scan or replica'},'webgl':'not yet validated'}
(out.parent/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
