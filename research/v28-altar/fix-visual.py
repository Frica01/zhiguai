import pathlib,hashlib,json,base64
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);B=pathlib.Path('_accepted')
sha=lambda b:hashlib.sha256(b).hexdigest()
A=(B/'A.html').read_text();H=(B/'H.html').read_bytes()
assert sha(A.encode())=='4aedc6b298d912d09a77b7922bcd51aa05ff699b2dd5166be9ac439321268cfc'
assert sha(H)=='033f256bbddfd47ed7632434c090bb85ffe6700275cad37a8f5bc546d0646f58'
data=(B/'sanqing-original.jpg').read_bytes();assert sha(data)=='341197f12be5f5b9c193b135823225a3235513302133ab41d240068e090234b0'
receipt=json.loads((B/'sanqing-source.json').read_text());assert receipt['sha256']==sha(data)
s=A;patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a[:100];s=s.replace(a,b,1);patches.append((a,b))
encoded=base64.b64encode(data).decode()
patch("'data:image/jpeg;base64,"+encoded+"',scene,false,false,B.Texture.TRILINEAR_SAMPLINGMODE","'data:image/jpeg;base64,"+encoded+"',scene,false,true,B.Texture.TRILINEAR_SAMPLINGMODE")
patch("q.scaling.y=1+.11*Math.sin(t*8+i*2)+.06*Math.sin(t*15+i);","q.scaling.y=(i<2?.105:.084)*(1+.11*Math.sin(t*8+i*2)+.06*Math.sin(t*15+i));")
patch("flames:flames.map(q=>({y:q.position.y,scale:q.scaling.y,rotation:q.rotation.z}))","flames:flames.map((q,i)=>({y:q.position.y,scale:q.scaling.y/(i<2?.105:.084),height:q.scaling.y,rotation:q.rotation.z}))")
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==A
(E/'A.html').write_text(A);(E/'Q.html').write_text(s);(E/'sanqing-original.jpg').write_bytes(data)
(E/'sanqing-source.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
(E/'visual-build.json').write_text(json.dumps({'A':sha(A.encode()),'Q':sha(s.encode()),'H':sha(H),'source':receipt,'reversible':True,'scope':'portrait invertY and base-relative flame scale only'},indent=2))
