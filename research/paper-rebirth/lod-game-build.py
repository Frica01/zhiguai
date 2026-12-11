import pathlib,hashlib,json,trimesh,numpy as np
D=pathlib.Path('evidence');D.mkdir(exist_ok=True)
A=pathlib.Path('_ab');N=pathlib.Path('_lod');sha=lambda b:hashlib.sha256(b).hexdigest()
H=(A/'candidate.html').read_text();C=(A/'baseline.html').read_text()
assert sha(H.encode())=='e645a0d69bb7a89ff381f1ad0e77baa45fa4dc212d92fe26916a0c00cb9d38b5'
assert sha(C.encode())=='a443615ccac3366bbba9fd421b7c2bc845a436634cee9209f47f025fc35b158a'
r=json.loads((N/'native-lod-report.json').read_text());assert [x['actual_triangles'] for x in r['lods']]==[447,198,116]
p=N/'lod-450.glb';assert sha(p.read_bytes())=='c6b2f51ecea9c1b3027daac41af1d6b98166b6bea86704c22d457ed480b1d4c1'
s=trimesh.load(p,force='scene',process=False);data={};total=0
for n in s.graph.nodes_geometry:
 t,g=s.graph[n];m=s.geometry[g];k=m.visual.material.name.removesuffix(' paper')
 assert k in ('ivory','ink','inner','gold','red','seam') and k not in data and np.allclose(t,np.eye(4)) and np.all(m.area_faces>1e-10)
 total+=len(m.faces);data[k]={'p':m.vertices.round(5).flatten().tolist(),'i':m.faces.flatten().tolist()}
assert len(data)==6 and total==447
old=(A/'horse-mesh.json').read_text();assert H.count(old)==1 and sha(old.encode())=='ab2e255dace5a65126ad6709ff8811e00e1a0c849959be4d0dc37b27daf346a6'
raw=json.dumps(data,separators=(',',':'));L=H.replace(old,raw,1);assert L.replace(raw,old,1)==H
(D/'L.html').write_text(L);(D/'build.json').write_text(json.dumps({'H':sha(H.encode()),'C':sha(C.encode()),'L':sha(L.encode()),'triangles':447,'total_scene_expected':172330,'over_budget':330,'bounds':s.bounds.tolist(),'reversible':True,'status':'research only'},indent=2))
