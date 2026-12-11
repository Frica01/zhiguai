import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
J=pathlib.Path('_base/J.html').read_text();s=J
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(J)=='6541f80ee0dfdfec6ac7ca2efa36b81b676f5b98ec62887c61d2b064f3819502'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch('diam>.5?.94+.06*Math.cos(10*a)', 'diam>.5?.988+.012*Math.cos(8*a)')
patch('diam>.5?.88+.10*Math.cos(10*a)', 'diam>.5?.985+.009*Math.cos(8*a)')
patch("ivory.emissiveColor=C('#b0a38b');","ivory.disableLighting=true;ivory.diffuseColor=C('#d8cfb9').scale(.18);ivory.specularColor=C('#000000');ivory.emissiveColor=C('#d8cfb9').scale(.70);")
patch("ivory.emissiveColor=C('#958873').scale(1+.045*Math.sin(t*1.6));","ivory.emissiveColor=C('#d8cfb9').scale(.70+.018*Math.sin(t*1.6));")
patch('V0.20 · 灯影纸魂 · 玉灯垂月','V0.20 · 灯影纸魂 · 玉灯匀光')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==J
(E/'J.html').write_text(J);(E/'K.html').write_text(s)
(E/'soft-build.json').write_text(json.dumps({'J':sha(J),'K':sha(s),'reversible':True,'scope':'white only: 80% lower radial ripple, 91% lower vertex shade amplitude, even warm paper, same size and sway'},indent=2))
