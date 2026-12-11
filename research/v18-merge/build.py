import ast,pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
R=pathlib.Path('_story/R.html').read_text();T=pathlib.Path('_story/T.html').read_text()
W=pathlib.Path('_wind/W.html').read_text()
assert sha(R)=='30c56203428fe23358d464ae8eb431e4b7c50fdc15ff5ec3f32d2e75a5118c7e' and sha(pathlib.Path('_wind/R.html').read_text())==sha(R)
assert sha(T)=='85a773cb8f60e36892b00e77f0b7933695d9d25eb51b2f7579910e2d997cbb17'
assert sha(W)=='395fed677c4dffe1c5f705cf6ddf895811647fe7ec2a544956fd52fbd9621402'
patches=[]
for n in ast.parse(pathlib.Path('research/v18-story/build.py').read_text()).body:
 if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='patch':
  patches.append(tuple(ast.literal_eval(a) for a in n.value.args))
assert len(patches)==7
def apply(s,pairs):
 for a,b in pairs:
  assert s.count(a)==1,a
  s=s.replace(a,b,1)
 return s
assert apply(R,patches)==T
merged=[(a,b) if a!='V0.16 · 荒山有异 · 古龛应魄' else ('V0.17 · 烛影摇红','V0.18 · 义庄初望 · 烛影摇红') for a,b in patches]
U=apply(W,merged);assert apply(U,[(b,a) for a,b in reversed(merged)])==W
(E/'U.html').write_text(U);(E/'merge-build.json').write_text(json.dumps({'R':sha(R),'T':sha(T),'W':sha(W),'U':sha(U),'patches':len(merged),'reversible':True},indent=2))
