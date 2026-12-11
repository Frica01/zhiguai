import pathlib,hashlib,json,re,base64
from PIL import Image
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);B=pathlib.Path('_failed')
sha=lambda b:hashlib.sha256(b).hexdigest()
H=(B/'H.html').read_bytes();A=(B/'A.html').read_text()
assert sha(H)=='033f256bbddfd47ed7632434c090bb85ffe6700275cad37a8f5bc546d0646f58'
assert sha(A.encode())=='525db331e4fe7efd7d3c363a8a7ea5c8be8872e25fee1557b197fb7a1f2db706'
data=(B/'sanqing-original.jpg').read_bytes();assert sha(data)=='341197f12be5f5b9c193b135823225a3235513302133ab41d240068e090234b0'
receipt=json.loads((B/'sanqing-source.json').read_text());assert receipt['sha256']==sha(data)
with Image.open(B/'sanqing-original.jpg') as im:assert im.format=='JPEG' and im.size==(358,512);im.verify()
assert A.count(base64.b64encode(data).decode())==1
a=A.index(" const bt=new B.DynamicTexture('original bagua graphic'");b=A.index(" const bm=mat(",a);old=A[a:b];new=re.sub(r'\bbc\b','baguaCtx',old)
assert new!=old;Q=A[:a]+new+A[b:];assert Q.replace(new,old,1)==A
(E/'H.html').write_bytes(H);(E/'A.html').write_text(Q)
(E/'sanqing-original.jpg').write_bytes(data);(E/'sanqing-source.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
(E/'altar-build.json').write_text(json.dumps({'H':sha(H),'A':sha(Q.encode()),'previous_A':sha(A.encode()),'source':receipt,'reversible':True,'scope':'only rename duplicate bagua canvas context bc'},indent=2))
