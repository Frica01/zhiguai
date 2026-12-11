import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
L=pathlib.Path('_lantern/L.html').read_text()
W=pathlib.Path('_hall/W.html').read_text()
Z=pathlib.Path('_visual/Z.html').read_text()
assert sha(L)=='a1e271db33855b709d61081a6657065f5db41d9ed89b0d42d9e4b4a4dc6b7a2a'
assert sha(W)=='395fed677c4dffe1c5f705cf6ddf895811647fe7ec2a544956fd52fbd9621402'
assert sha(Z)=='1ffc2e3f05d4de99a9087e52cabee19f8d40128d7563972ffb37dfb8b8a227ed'
def segment(s,a,b):
 assert s.count(a)==1 and s.count(b)==1
 i=s.index(a);j=s.index(b,i);return s[i:j]
def apply(s,patches):
 for a,b in patches:
  assert s.count(a)==1,a[:120]
  s=s.replace(a,b,1)
 return s
def reverse(s,patches):return apply(s,[(b,a) for a,b in reversed(patches)])
css=segment(Z,'#hall-inspect{','</style><canvas id="view">')
html=segment(Z,'<button id="hall-inspect" hidden>','<span id="hint">')
hall=segment(Z,'// V0.19: a small open-front mortuary hall','// Moon and sparse drifting fog cards, actual spatial depth.')
pairs=[
 ('</style><canvas id="view">',css+'</style><canvas id="view">'),
 ('<span id="hint">',html+'<span id="hint">'),
 ('// Moon and sparse drifting fog cards, actual spatial depth.',hall+'// Moon and sparse drifting fog cards, actual spatial depth.'),
 ('visitors.step(dt,elapsed);','visitors.step(dt,elapsed);mortuary.sync();'),
 ('visitors.reset();','visitors.reset();mortuary.reset();'),
 ('start.onclick=begin;','start.onclick=begin;document.getElementById(\'hall-inspect\').onclick=()=>{mortuary.interact();mortuary.sync()};'),
 ('paused=v;menu.hidden=!v;','paused=v;menu.hidden=!v;mortuary.sync();'),
 ('shrineResponse:()=>visitors.shrineInfo(),','shrineResponse:()=>visitors.shrineInfo(),mortuary:()=>mortuary.inspect(),')]
assert apply(W,pairs+[('V0.17 · 烛影摇红','V0.19 · 义庄探秘 · 停灵堂样板')])==Z
# Material-only local correction. Keep all ground shapes, locations and falling motion.
old="const paperM=['#c1a35c','#c9c6b5','#51483f','#88745b','#372e28'].map((c,i)=>{const m=mat('joss debris '+i,c);m.backFaceCulling=false;m.emissiveColor=C(['#61502b','#62635c','#292521','#483b30','#191815'][i]);return m;});"
new="const paperM=['#b99b52','#c6c0af','#696158','#aa926b','#51453a'].map((c,i)=>{const m=mat('joss debris '+i,c);m.backFaceCulling=false;m.disableLighting=true;m.diffuseColor=C(c).scale(.30);m.emissiveColor=C(c).scale(.68);return m;});"
P=apply(L,[(old,new)])
patches=pairs+[
 ('V0.20 · 灯影纸魂','V0.20 · 灯影纸魂 · 义庄探秘'),
 ('#hall-clue[hidden]{display:none}', '#hall-clue[hidden]{display:none}#road-story:not([hidden])~#hall-clue{bottom:105px}')]
# Caption guard only where the two existing overlays can coexist.
F=apply(P,patches);assert reverse(F,patches)==P and reverse(P,[(old,new)])==L
for name,s in [('L',L),('P',P),('F',F)]: (E/(name+'.html')).write_text(s)
(E/'integration-build.json').write_text(json.dumps({'L':sha(L),'P':sha(P),'F':sha(F),'W':sha(W),'Z':sha(Z),'hall_patches':len(pairs),'reversible':True,'scope':'exact Z local hall; local paper color correction; caption overlap guard; no map change'},indent=2))
