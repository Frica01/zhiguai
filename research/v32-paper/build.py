import pathlib,json,hashlib
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);V=pathlib.Path('_base/V.html').read_text();sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(V)=='ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
art=pathlib.Path('research/v32-paper/paper.js').read_text()
a='const gait=(()=>{';assert V.count(a)==1
s=V.replace(a,art+'\n'+a,1)
b='window.qa={mobile:mobileInspect,';c='window.qa={paperSet:()=>paperSet.inspect(),mobile:mobileInspect,'
assert s.count(b)==1;s=s.replace(b,c,1)
assert s.replace(c,b,1).replace(art+'\n'+a,a,1)==V
(E/'V.html').write_text(V);(E/'P.html').write_text(s)
(E/'build.json').write_text(json.dumps({'V':sha(V),'P':sha(s),'reversible':True},indent=2))
