import pathlib,json,hashlib
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
S=pathlib.Path('_base/S.html').read_text();sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(S)=='7202097b666b94b8ffdc6758f4fbff119ce8480b43986dfa0d0da0d396247d96'
a="""  for(const dir of [-1,1]){
   strip(t=>[center[0]+side*.03*Math.sin(2*Math.PI*t),center[1]+.20*Math.sin(2*Math.PI*t),center[2]+dir*.40*Math.sin(Math.PI*t)],.20,.10);
   strip(t=>[center[0]+side*.08*t,center[1]-.68*t,center[2]+dir*.23*t+.08*Math.sin(3*t)],.16,.11);
  }"""
b="""  // Irregular layered fabric bunch, not mirrored loops or a tied bow.
  for(let k=0;k<5;k++){
   const phase=k*1.73+z0*.13+side*.7;
   strip(t=>[center[0]+side*(.045+.023*k+.045*Math.sin(t*10+phase)),
     center[1]+.15*Math.sin(t*6.4+phase)-.15*t,
     center[2]+.13*Math.cos(t*7.8+phase)+.085*Math.sin(t*15+phase)],.16+(k%3)*.018,.055);
  }
  for(let k=0;k<3;k++){
   const phase=k*2.2+z0*.11;
   strip(t=>[center[0]+side*(.05+.11*t+.035*Math.sin(t*5+phase)),
    center[1]-.10-(.48+.11*k)*t+.027*Math.sin(t*8+phase),
    center[2]+(k-1)*.095+(.055+.035*k)*Math.sin(t*5+phase)],.12+.017*k,.10);
  }"""
assert S.count(a)==1
C=S.replace(a,b,1);assert C.replace(b,a,1)==S
(E/'S.html').write_text(S);(E/'C.html').write_text(C)
(E/'cluster-build.json').write_text(json.dumps({'S':sha(S),'C':sha(C),'reversible':True,'scope':'asymmetric central silk folds and three uneven tails only; retain spokes, posts, lamps, story'},indent=2))
