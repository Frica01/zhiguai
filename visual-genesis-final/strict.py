import sys, heapq, hashlib,json
from pathlib import Path
import numpy as np,trimesh
from PIL import Image,ImageDraw
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='5d596500f759c5e3ae771ef5f5cdb689d9028b750dc07ccf9b981d648a3d5f8c'
raw=trimesh.load(src,force='mesh',process=False); v=raw.vertices.copy(); col=raw.visual.vertex_colors.copy().astype(float); f=raw.faces.copy();alive=np.ones(len(f),bool);active=np.ones(len(v),bool);vf=[set() for _ in v]; adj=[set() for _ in v]; version=np.zeros(len(v),int);Q=np.zeros((len(v),4,4)); count=len(f);heap=[]
for i,t in enumerate(f):
 for a in t: vf[a].add(i);adj[a].update(int(b) for b in t if b!=a)
 p=np.r_[raw.face_normals[i],-raw.face_normals[i]@v[t[0]]];Q[t]+=np.outer(p,p)
def push(a,b):
 if a>b:a,b=b,a
 if not active[a] or not active[b]:return
 q=Q[a]+Q[b]; mid=(v[a]+v[b])*.5; cand=np.array([v[a],v[b],mid]);h=np.c_[cand,np.ones(3)];cost=np.einsum('ij,jk,ik->i',h,q,h); k=int(np.argmin(cost)); c=float(cost[k]+.0003*np.linalg.norm(v[a]-v[b])**2+1e-7*np.linalg.norm(col[a,:3]-col[b,:3])**2*np.linalg.norm(v[a]-v[b])**2);heapq.heappush(heap,(c,a,b,int(version[a]),int(version[b]),k))
for a in range(len(v)):
 for b in adj[a]:
  if a<b:push(a,b)
def snapshot(target):
 used,idx=np.unique(f[alive].reshape(-1),return_inverse=True); m=trimesh.Trimesh(vertices=v[used],faces=idx.reshape(-1,3),vertex_colors=np.clip(col[used],0,255).astype(np.uint8),process=False);p=out/f'pine-strict-{target}.glb';p.write_bytes(m.export(file_type='glb'));m=trimesh.load(p,force='mesh',process=False); e=np.bincount(m.edges_unique_inverse);r={'target':target,'triangles':len(m.faces),'vertices':len(m.vertices),'components':len(m.split(only_watertight=False)),'watertight':bool(m.is_watertight),'winding':bool(m.is_winding_consistent),'nonmanifold_edges':int((e>2).sum()),'boundary_edges':int((e==1).sum()),'degenerate_faces':int((m.area_faces<=1e-12).sum()),'sha256':sha(p),'bytes':p.stat().st_size}; print(r,flush=True);return m,r
models=[('raw',raw)]; reports={}
for target in (1500,1000):
 while count>target and heap:
  _,a,b,va,vb,k=heapq.heappop(heap)
  if not active[a] or not active[b] or version[a]!=va or version[b]!=vb or b not in adj[a]:continue
  shared=vf[a]&vf[b]
  if len(shared)!=2:continue
  opposite=set(int(c) for i in shared for c in f[i] if c not in (a,b))
  if len(opposite)!=2 or adj[a]&adj[b]!=opposite:continue
  # Tetrahedron collapse would create duplicate faces; refuse.
  rest=(vf[a]|vf[b])-shared
  if len(rest)<=2:continue
  pos=(v[a],v[b],(v[a]+v[b])*.5)[k].copy(); ri=np.array(sorted(rest)); old=f[ri];new=old.copy();new[new==b]=a
  if len({tuple(sorted(t)) for t in new})!=len(new):continue
  p0=v[old];p1=v[new].copy();p1[new==a]=pos
  n0=np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0]);n1=np.cross(p1[:,1]-p1[:,0],p1[:,2]-p1[:,0]);l0=np.linalg.norm(n0,axis=1);l1=np.linalg.norm(n1,axis=1)
  if np.any(l1<=2e-12) or np.any(np.einsum('ij,ij->i',n0,n1)<.15*l0*l1):continue
  touched=adj[a]|adj[b]|{a,b}; affected=vf[a]|vf[b]
  for i in affected:
   for c in f[i]:vf[c].discard(i)
  for i in shared:alive[i]=False
  f[ri]=new
  for i in ri:
   for c in f[i]:vf[c].add(int(i))
  v[a]=pos;Q[a]+=Q[b];col[a]=(col[a],col[b],(col[a]+col[b])*.5)[k];active[b]=False;count-=2
  for c in touched:
   adj[c]=set(int(x) for i in vf[c] for x in f[i] if x!=c);version[c]+=1
  edges=set((min(c,d),max(c,d)) for c in touched if active[c] for d in adj[c] if active[d]);
  for c,d in edges:push(c,d)
 m,r=snapshot(target);reports[str(target)]=r;models.append((str(target),m))
# report all candidates; fixed CPU view
c=raw.bounds.mean(0);scale=250/max(raw.extents);im=Image.new('RGB',(1200,330*len(models)),(36,47,48));dr=ImageDraw.Draw(im)
for j,(name,m) in enumerate(models):
 for i,(az,el) in enumerate([(0,10),(90,10),(180,10),(270,25)]):
  a,b=np.radians([az,el]);vvw=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]);r=np.array([-np.sin(a),np.cos(a),0]);u=np.cross(vvw,r);vv=m.vertices-c;xy=np.c_[vv@r,-vv@u]*scale+[i*300+150,j*330+170];depth=(vv@vvw)[m.faces].mean(1);colors=m.visual.vertex_colors[m.faces,:3].mean(1);shade=.7+.3*np.clip(m.face_normals@np.array([.3,-.4,.866]),0,1)
  for k in np.argsort(depth):dr.polygon([tuple(q) for q in xy[m.faces[k]]],fill=tuple(np.clip(colors[k]*shade[k],0,255).astype(int)))
  dr.text((i*300+8,j*330+8),f'{name} / az {az} / {len(m.faces)} triangles',fill='white')
im.save(out/'strict-preview.png');(out/'strict-report.json').write_text(json.dumps({'source_sha256':sha(src),'candidates':reports,'method':'local QEM edge collapse with link condition, orientation and degeneracy checks; CPU projections'},indent=2))
