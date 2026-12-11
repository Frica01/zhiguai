import pathlib,json,hashlib
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
def get(folder,n,h):
 s=pathlib.Path(folder,n+'.html').read_text();assert sha(s)==h;return s
F=get('_floor','F','f60905daf9e5c2ed24d8f47f0db36ac8ea5d667640bad4777b60614da9fcc8fc')
L=get('_floor','L','322dd61806871bf5192d31b83b9faef1455d6b43e6412046e2bb72d7b0285449')
W=get('_warm','W','8fe42fe29fc0d821886110dd2f466a1dd8ae36dcc8e5a445e4e78acfdf0e1d18')
assert F==get('_warm','F',sha(F))
a="floorMat.emissiveColor=C('#b5b3ac');floorMat.diffuseColor=C('#000000');"
b="floorMat.emissiveColor=C('#000000');floorMat.diffuseColor=C('#000000');"
assert F.count(a)==W.count(a)==1 and F.replace(a,b,1)==L
H=W.replace(a,b,1);assert H.replace(b,a,1)==W
# Independently verify the exact narrative patch and the commuting merge.
def sec(s):
 i=s.index('const roadStory=(()=>{');j=s.index('function tick(dt)',i);return s[i:j]
p='menu.hidden=!v;mortuary.sync();keys.clear();';q='menu.hidden=!v;mortuary.sync();roadStory.sync();keys.clear();'
assert F.replace(sec(F),sec(W),1).replace(p,q,1)==W
assert L.replace(sec(L),sec(W),1).replace(p,q,1)==H
(E/'H.html').write_text(H)
(E/'merge-build.json').write_text(json.dumps({'F':sha(F),'L':sha(L),'W':sha(W),'H':sha(H),'reversible':True,'commutes':True,'scope':'only two independently accepted patches; no novel game behavior'},indent=2))
