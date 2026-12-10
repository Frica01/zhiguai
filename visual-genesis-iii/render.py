from pathlib import Path
import json,hashlib
import numpy as np,trimesh
from PIL import Image,ImageDraw
E=Path('pine-reconstruction-evidence');d=E/'pine';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
models=[trimesh.load(d/(name+'.glb'),force='mesh',process=False) for name in ['raw','light']]
center=models[0].bounds.mean(0);scale=240/max(models[0].extents)
canvas=Image.new('RGB',(1200,660),(36,47,48));dr=ImageDraw.Draw(canvas)
audit={}
for j,m in enumerate(models):
 name=['raw','light'][j];p=d/(name+'.glb');assert np.isfinite(m.vertices).all();assert m.faces.min()>=0 and m.faces.max()<len(m.vertices)
 audit[name]={'sha256':sha(p),'triangles':len(m.faces),'vertices':len(m.vertices),'watertight':bool(m.is_watertight),'winding':bool(m.is_winding_consistent),'nonmanifold_edges':int(np.sum(np.bincount(m.edges_unique_inverse)>2)),'boundary_edges':int(np.sum(np.bincount(m.edges_unique_inverse)==1)),'components':len(m.split(only_watertight=False)),'bounds':m.bounds.tolist(),'bytes':p.stat().st_size}
 for i,(az,el) in enumerate([(0,10),(90,10),(180,10),(270,25)]):
  a,b=np.radians([az,el]);v=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]);r=np.array([-np.sin(a),np.cos(a),0]);u=np.cross(v,r);vtx=m.vertices-center;xy=np.c_[vtx@r,-vtx@u]*scale+[i*300+150,j*330+170];depth=(vtx@v)[m.faces].mean(1);color=m.visual.vertex_colors[m.faces,:3].mean(1);shade=.7+.3*np.clip(m.face_normals@np.array([.3,-.4,.866]),0,1)
  for f in np.argsort(depth):
   dr.polygon([tuple(q) for q in xy[m.faces[f]]],fill=tuple(np.clip(color[f]*shade[f],0,255).astype(int)))
  dr.text((i*300+8,j*330+8),f'{name} / az {az} / {len(m.faces)} triangles',fill='white')
assert audit['light']['triangles']<=1000
canvas.save(E/'multi-view.png');audit['render']='CPU sorted triangle projection of reimported GLB, not engine or GPU; fixed scale';(E/'audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit))
