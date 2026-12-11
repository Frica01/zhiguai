import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
F=pathlib.Path('_base/F.html').read_text();sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(F)=='f60905daf9e5c2ed24d8f47f0db36ac8ea5d667640bad4777b60614da9fcc8fc'
a="floorMat.emissiveColor=C('#b5b3ac');floorMat.diffuseColor=C('#000000');"
b="floorMat.emissiveColor=C('#000000');floorMat.diffuseColor=C('#000000');"
assert F.count(a)==1;L=F.replace(a,b,1);assert L.replace(b,a,1)==F
(E/'F.html').write_text(F);(E/'L.html').write_text(L)
(E/'floor-build.json').write_text(json.dumps({'F':sha(F),'L':sha(L),'reversible':True,'scope':'remove additive white emissive tint; preserve brick texture, geometry, collision, story and audio'},indent=2))
