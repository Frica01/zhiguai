import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
B=pathlib.Path('_accepted')
J=(B/'J.html').read_text();V=(B/'V.html').read_text()
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(J)=='57aab270353cd8afdade5111c611bfb8e993514d14f548a4514dfd2a97dfb44c' and sha(V)=='ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
old=json.loads((B/'report.json').read_text());assert not old['errors'] and all(len(old['rows'][k][m])==48 for k in ('V','J','V2') for m in ('first','third','steady'))
a="for(const m of [nearSkin,nearCloth,nearCuff]){m.diffuseTexture=m.diffuseTexture.clone();m.diffuseTexture.updateSamplingMode(B.Texture.TRILINEAR_SAMPLINGMODE);m.diffuseTexture.anisotropicFilteringLevel=8;}"
b="""for(const [m,data,name] of [[nearSkin,HAND_TEXTURES.skin,'dry skin'],[nearCloth,HAND_TEXTURES.sleeve,'woven cloth'],[nearCuff,HAND_TEXTURES.cuff,'silk cuff']]){m.diffuseTexture=viewTexture('first person fresh '+name,data);m.diffuseTexture.updateSamplingMode(B.Texture.TRILINEAR_SAMPLINGMODE);m.diffuseTexture.anisotropicFilteringLevel=8;}"""
assert J.count(a)==1;K=J.replace(a,b,1);assert K.replace(b,a,1)==J
(E/'V.html').write_text(V);(E/'K.html').write_text(K)
(E/'build.json').write_text(json.dumps({'V':sha(V),'J':sha(J),'K':sha(K),'reversible':True,'scope':'rebuild dedicated dynamic textures from original verified RGBA rather than clone blank texture'},indent=2))
