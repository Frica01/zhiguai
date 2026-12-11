import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
def load(folder,name,digest):
 s=pathlib.Path(folder,name+'.html').read_text();assert sha(s)==digest,(name,sha(s));return s
M=load('_soft','M','75c1d58d7503f075527e3e585291f4aaa416967e3af35c5a439eb5618891882e')
J=load('_soft','J','6541f80ee0dfdfec6ac7ca2efa36b81b676f5b98ec62887c61d2b064f3819502')
G=load('_gate','G','cadcadf7fc8ba9133807211e6eece40d5c0ee2ac3bb48d71ea81b1db1911b099')
F=load('_base','F','b67fc0799db572c3ed60c6c2770b8a46cbcc52f74a9900c4f9b5fbd6f36b465f')
T=load('_seal','T','c7be40c12cd387788f33a20c7bc35acf64f416af6b6ce10b71204b7eaa566e2c')
def section(s,a,b):
 assert s.count(a)==1 and s.count(b)==1
 return s[s.index(a):s.index(b,s.index(a))]
def apply(s,ps):
 for a,b in ps:
  assert s.count(a)==1,a[:100]
  s=s.replace(a,b,1)
 return s
def reverse(s,ps):return apply(s,[(b,a) for a,b in reversed(ps)])
g=[("box('gate sign',gx,gy+3.15,gz-.37,2.65,.68,.15,wood)","box('gate sign',gx,gy+3.17,gz-.40,3.05,.82,.20,wood)"),(section(J,"const signT=new B.DynamicTexture('gate inscription'","const glowT=new B.DynamicTexture('lamp halo'"),section(G,'// Original film-inspired worn wooden gate plaque; geometry remains editable.',"const glowT=new B.DynamicTexture('lamp halo'")),('festival:()=>festival.inspect(),','festival:()=>festival.inspect(),gateArt:()=>gateArt.inspect(),')]
assert apply(J,g+[('V0.20 · 灯影纸魂 · 玉灯垂月','V0.22 · 古门遗韵')])==G
seal=[(section(F,' const sensor={x:ax,z:az-1.25};let observed=false;',' return {inspect,interact,sync,reset};'),section(T,' // V0.21: a paper seal actually attached to the closed coffin lid; original fictional text.',' return {inspect,interact,sync,reset};'))]
assert apply(F,seal+[('V0.20 · 灯影纸魂 · 义庄探秘','V0.21 · 棺中旧事')])==T
light=[("ivory.emissiveColor=C('#e9e2d2').scale(.86);","ivory.emissiveColor=C('#f3f6ff').scale(.96);"),("ivory.emissiveColor=C('#e9e2d2').scale(.86+.018*Math.sin(t*1.6));","ivory.emissiveColor=C('#f3f6ff').scale(.96+.012*Math.sin(t*1.6));")]
N=apply(M,light);assert reverse(N,light)==M
ps=g+seal+[('V0.20 · 灯影纸魂 · 玉灯匀光','V0.22 · 白灯照夜 · 棺中旧事')]
H=apply(N,ps);assert reverse(H,ps)==N
for name,s in [('M',M),('N',N),('H',H)]: (E/(name+'.html')).write_text(s)
(E/'pale-build.json').write_text(json.dumps({'M':sha(M),'N':sha(N),'H':sha(H),'G':sha(G),'T':sha(T),'reversible':True,'scope':'only white emissive color and intensity, exact independently accepted gate and seal patches'},indent=2))
