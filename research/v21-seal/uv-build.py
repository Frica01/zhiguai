import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
S=pathlib.Path('_accepted/S.html').read_text()
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(S)=='9523e0b4c0937045d0220bbfa225465b8e6fbda6e3ed9378ac4914efb2bf55b9'
a='null,[0,1,1,1,1,0,0,0],sealMat';b='null,[0,0,1,0,1,1,0,1],sealMat'
assert S.count(a)==1
T=S.replace(a,b,1);assert T.count(b)==1 and T.replace(b,a,1)==S
(E/'S.html').write_text(S);(E/'T.html').write_text(T)
(E/'uv-build.json').write_text(json.dumps({'S':sha(S),'T':sha(T),'scope':'vertical UV flip of exactly one seal plane, reversible'},indent=2))
