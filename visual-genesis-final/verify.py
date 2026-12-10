import json,hashlib,sys
from pathlib import Path
import numpy as np,trimesh
p=Path(sys.argv[1]);out=Path(sys.argv[2]);lock=json.loads(Path('visual-genesis-final/lock.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert (p/'checkout.txt').read_text().strip()==lock['source_commit']
assert sha(p/'pine/raw.glb')==lock['raw_sha256']
raw=trimesh.load(p/'pine/raw.glb',force='mesh',process=False)
assert len(raw.faces)==13388 and raw.is_watertight and raw.is_winding_consistent
old=trimesh.load(p/'pine/light.glb',force='mesh',process=False)
assert int((np.bincount(old.edges_unique_inverse)>2).sum())==17
results={}
for t in [1500,1000]:
 f=out/f'pine-strict-{t}.glb';m=trimesh.load(f,force='mesh',process=False);edges=np.bincount(m.edges_unique_inverse)
 r={'triangles':len(m.faces),'components':len(m.split(only_watertight=False)),'nonmanifold_edges':int((edges>2).sum()),'boundary_edges':int((edges==1).sum()),'degenerate_faces':int((m.area_faces<=1e-12).sum()),'watertight':bool(m.is_watertight),'winding':bool(m.is_winding_consistent),'sha256':sha(f)}
 assert np.isfinite(m.vertices).all() and m.faces.min()>=0 and m.faces.max()<len(m.vertices)
 assert r['triangles']==t and all(r[k]==v for k,v in lock['required'].items())
 r['local_byte_match']=r['sha256']==lock['local_reference'][str(t)]
 results[str(t)]=r
(out/'final-audit.json').write_text(json.dumps({'results':results,'scope':'closed vertex-colored pine fixture only; no global self-intersection, vertex-link, game or phone claim'},indent=2))
print(json.dumps(results))
assert all(r['local_byte_match'] for r in results.values()),'remote geometry matches but exact local bytes differ; investigate without lowering gate'
