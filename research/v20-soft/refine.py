import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
J=pathlib.Path('_base/J.html').read_text();K=pathlib.Path('_base/K.html').read_text();s=K
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(J)=='6541f80ee0dfdfec6ac7ca2efa36b81b676f5b98ec62887c61d2b064f3819502'
assert sha(K)=='626e95c068039e7a5ed6dc697eb8f72216f467357d7b05adb477d5603c62a62d'
old='diam>.5?.985+.009*Math.cos(8*a)';new='diam>.5?.94+.045*Math.sin(Math.PI*rings[j][0])+.007*Math.cos(8*a)'
assert s.count(old)==1;s=s.replace(old,new,1)
a="ivory.emissiveColor=C('#d8cfb9').scale(.70);";b="ivory.emissiveColor=C('#e9e2d2').scale(.86);"
c="ivory.emissiveColor=C('#d8cfb9').scale(.70+.018*Math.sin(t*1.6));";d="ivory.emissiveColor=C('#e9e2d2').scale(.86+.018*Math.sin(t*1.6));"
assert s.count(a)==s.count(c)==1;s=s.replace(a,b,1).replace(c,d,1)
assert s.replace(d,c,1).replace(b,a,1).replace(new,old,1)==K
(E/'J.html').write_text(J);(E/'K.html').write_text(K);(E/'M.html').write_text(s)
(E/'soft-build.json').write_text(json.dumps({'J':sha(J),'K':sha(K),'M':sha(s),'reversible':True,'scope':'only soft white paper brightness and broad vertical gradient, maintain 8 shallow lobes and exact dimensions'},indent=2))
