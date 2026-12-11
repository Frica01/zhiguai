import numpy as np, trimesh as tm, json, pathlib, hashlib, math
D=pathlib.Path('evidence');D.mkdir(exist_ok=True)
P={};F={};COL={'ivory':'#c3b598','ink':'#29282a','red':'#943e38','gold':'#c39b53','seam':'#95866b','inner':'#aa7462'}
def add(k,p,f):
 p=np.asarray(p,float); f=np.asarray(f,int);P.setdefault(k,[]);F.setdefault(k,[]);n=sum(len(a) for a in P[k]);P[k].append(p);F[k].append(f+n)
def tube(k,rows,n=10,crease=.015):
 centers=np.array([r[:3] for r in rows]);p=[]
 for i,(x,y,z,a,b) in enumerate(rows):
  t=centers[min(i+1,len(rows)-1)]-centers[max(i-1,0)];t/=np.linalg.norm(t);side=np.array([0.,0.,1.]);side-=t*np.dot(t,side);side/=np.linalg.norm(side);u=np.cross(side,t)
  for j in range(n):
   v=2*math.pi*j/n;w=1+crease*math.cos(3*v+i*.3);p.append(np.array([x,y,z])+u*a*math.cos(v)*w+side*b*math.sin(v)*w)
 f=[]
 for i in range(len(rows)-1):
  for j in range(n):a=i*n+j;b=i*n+(j+1)%n;c=b+n;d=a+n;f.extend([[a,b,c],[a,c,d]])
 p.extend([centers[0],centers[-1]]);a=len(p)-2;b=a+1
 for j in range(n):f.extend([[a,(j+1)%n,j],[b,(len(rows)-1)*n+j,(len(rows)-1)*n+(j+1)%n]])
 m=tm.Trimesh(vertices=p,faces=f,process=False);m.fix_normals();add(k,m.vertices,m.faces)
def patch(k,p):add(k,p,[[0,i,i+1] for i in range(1,len(p)-1)])
tube('ivory',[(-.55,.66,0,.08,.075),(-.48,.68,0,.20,.15),(-.33,.68,0,.25,.21),(-.10,.66,0,.24,.23),(.12,.68,0,.22,.215),(.30,.72,0,.215,.175),(.39,.76,0,.11,.10)],12)
tube('ivory',[(.22,.69,0,.17,.15),(.30,.83,0,.19,.145),(.36,1.00,0,.155,.112),(.38,1.15,0,.106,.085),(.43,1.23,0,.09,.077)],10)
tube('ivory',[(.38,1.225,0,.085,.079),(.48,1.23,0,.112,.095),(.58,1.17,0,.10,.085),(.67,1.10,0,.073,.071),(.73,1.07,0,.055,.063)],10)
for sign in [-1,1]:
 z=sign*.12
 for x,front in [(-.36,False),(.27,True)]:
  k=x if front else x-.035
  tube('ivory',[(x,.62,z,.105,.077),(x+(.014 if front else -.04),.46,z,.072,.061),(k,.31,z,.051,.047),(k+.018,.10,z,.042,.038),(k+.026,.063,z,.043,.041)],8)
  tube('ink',[(k+.026,.075,z,.048,.045),(k+.043,.025,z,.060,.050),(k+.043,.008,z,.058,.047)],8,0)
 tube('ivory',[(.405,1.28,sign*.061,.038,.032),(.39,1.38,sign*.081,.03,.025),(.41,1.44,sign*.086,.005,.006)],6)
 patch('inner',[(.422,1.30,sign*.084),(.40,1.405,sign*.103),(.385,1.34,sign*.103)])
 for k,cx,cy,cz,rx,ry in [('ink',.522,1.221,sign*.095,.037,.023),('ink',.688,1.081,sign*.067,.022,.012)]:
  pts=[(cx+rx*math.cos(t),cy+ry*math.sin(t),cz) for t in np.linspace(0,2*np.pi,13)[:-1]];patch(k,pts)
 patch('gold',[(.498,1.25,sign*.098),(.538,1.25,sign*.098),(.553,1.24,sign*.09),(.511,1.238,sign*.097)])
 xs=[-.31,-.20,-.07,.07,.17];ang=[0,.38,.80,1.22,1.66,1.95]
 pts=[(x,.68+.252*math.cos(t),sign*.238*math.sin(t)) for x in xs for t in ang];f=[]
 for i in range(len(xs)-1):
  for j in range(len(ang)-1):a=i*len(ang)+j;f.extend([[a,a+1,a+len(ang)+1],[a,a+len(ang)+1,a+len(ang)]])
 add('red',pts,f)
 patch('gold',[(-.305,.60,sign*.235),(.165,.60,sign*.235),(.16,.565,sign*.222),(-.30,.565,sign*.222)])
 patch('gold',[(-.075,.71,sign*.243),(-.01,.66,sign*.24),(-.075,.61,sign*.239),(-.14,.66,sign*.24)])
 patch('red',[(.49,1.26,sign*.091),(.515,1.265,sign*.094),(.646,1.105,sign*.082),(.626,1.094,sign*.084)])
 patch('red',[(.656,1.14,sign*.078),(.678,1.13,sign*.077),(.665,1.015,sign*.057),(.646,1.023,sign*.062)])
 patch('seam',[(-.47,.65,sign*.158),(-.46,.66,sign*.166),(-.31,.45,sign*.119),(-.32,.44,sign*.115)])
tube('ink',[(.39,1.31,0,.040,.07),(.31,1.22,0,.055,.058),(.245,1.08,0,.049,.047),(.18,.92,0,.043,.036),(.11,.84,0,.025,.024)],8)
tube('ink',[(-.49,.75,0,.055,.055),(-.60,.68,0,.061,.051),(-.66,.53,0,.048,.045),(-.68,.36,0,.032,.032),(-.70,.27,0,.014,.016)],8)
for x in [-.34,.25]:
 pts=[]
 for i in range(13):
  t=math.pi*.18+i/12*math.pi*1.64
  for xx in [x-.004,x+.004]:pts.append((xx,.68+.248*math.cos(t),.218*math.sin(t)))
 f=[]
 for i in range(12):a=i*2;f.extend([[a,a+1,a+3],[a,a+3,a+2]])
 add('seam',pts,f)
scene=tm.Scene();data={};total=0
for k in P:
 v=np.vstack(P[k]);f=np.vstack(F[k]);m=tm.Trimesh(vertices=v,faces=f,process=False);rgb=tuple(int(COL[k][i:i+2],16) for i in (1,3,5));m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(name=k,baseColorFactor=[*rgb,255],roughnessFactor=.94,metallicFactor=0,doubleSided=True));scene.add_geometry(m,node_name=k,geom_name=k);total+=len(f)
 data[k]={'p':v.round(5).flatten().tolist(),'i':f.flatten().tolist(),'color':COL[k]}
(D/'paper-horse.glb').write_bytes(scene.export(file_type='glb'));raw=json.dumps(data,separators=(',',':'));(D/'horse-mesh.json').write_text(raw)
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert total==1306 and sha(raw)=='ab2e255dace5a65126ad6709ff8811e00e1a0c849959be4d0dc37b27daf346a6',sha(raw)
C=pathlib.Path('_base/C.html').read_text();assert sha(C)=='a443615ccac3366bbba9fd421b7c2bc845a436634cee9209f47f025fc35b158a'
a=C.index('   // Horse is a hollow-looking');b=C.index('  records.push',a);old=C[a:b]
new='''   const data='''+raw+''';
   for(const [m,d] of Object.entries(data)){const key=m==='red'?'rose':m==='inner'?'rose':m==='seam'?'gold':m;const positions=[];for(let i=0;i<d.p.length;i+=3)positions.push(...pt(d.p[i],d.p[i+1],d.p[i+2]));const q=mesh('rebirth horse '+m,positions,d.i,null,null,palette[key]);q.isPickable=false;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(q);}
  }
'''
H=C[:a]+new+C[b:];assert H.replace(new,old,1)==C
assert sha(H)=='e645a0d69bb7a89ff381f1ad0e77baa45fa4dc212d92fe26916a0c00cb9d38b5'
(D/'baseline.html').write_text(C);(D/'candidate.html').write_text(H)
(D/'build.json').write_text(json.dumps({'C':sha(C),'H':sha(H),'mesh':sha(raw),'triangles':total,'bounds':scene.bounds.tolist(),'reversible':True,'status':'experimental geometry budget not authorized for production'},indent=2))
