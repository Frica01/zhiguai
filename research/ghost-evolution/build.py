import pathlib,json,re,hashlib,base64,sys
P=pathlib.Path('evidence');P.mkdir(exist_ok=True)
B=pathlib.Path('_base');raw=(B/'G.html').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='3f9f177af7caf51f1d0e6987885adeb7e182334ae64741e0ba99eff68f875292'
s=raw.decode();root=pathlib.Path(__file__).parent;track=sys.argv[1];assert track in ('procession','realm')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b,1)
meta={}
if track=='procession':
 # Retire unreachable third-person imported mesh, keep existing texture loader and old source artifact.
 m=re.search(r'const l2data=(\{[^\n]+\});',s);assert m
 d=json.loads(m[1]);n=len(base64.b64decode(d['i'],validate=True))//12;assert n==16000
 a=m.start();b=s.index('let third=false,camDistance=0',m.end());old=s[a:b];assert old.count('vd.applyToMesh(l2,true)')==1
 tex=d['texture']
 retired="""const l2data={texture:'"""+tex+"""'};
 let l2TextureLoaded=false,l2TextureError=null;
 const l2mat=new B.PBRMaterial('L2 projected cloth',scene);
 l2mat.albedoTexture=new B.Texture('data:image/png;base64,'+l2data.texture,scene,false,false,B.Texture.TRILINEAR_SAMPLINGMODE,()=>{l2TextureLoaded=true},(message,error)=>{l2TextureError=String(message||error||'texture decode failure')});
 l2mat.albedoTexture.wrapU=l2mat.albedoTexture.wrapV=B.Texture.CLAMP_ADDRESSMODE;
 for(const m of parts)m.setEnabled(false);
 function animateL2(g){}
 const l2Info=()=>({vertices:0,triangles:0,retired:true,retiredTriangles:16000,ready:l2mat.albedoTexture.isReady(),textureLoaded:l2TextureLoaded,textureError:l2TextureError,textureSize:l2mat.albedoTexture.getSize(),visible:false,rigEnabled:rig.isEnabled(),material:l2mat.name,motion:{amp:0,max:0,anchors:0,moved:0}});
"""
 s=s[:a]+retired+s[b:];meta['retiredTriangles']=n
 a=s.index('// Original four tall paper-umbrella shades.');b=s.index('// Environment follows actual moving shades',a);c=s.index("const graveButton=document.getElementById('grave-talk');",b)
 s=s[:a]+(root/'procession.js').read_text()+'\n'+(root/'weather.js').read_text()+'\n'+s[c:]
else:
 rep('// Original four tall paper-umbrella shades.',(root/'realm.js').read_text()+'\n// Original four tall paper-umbrella shades.')
 rep('roadStory.step(dt);finaleDawn.step(dt);','roadStory.step(dt);ghostRealm.step(dt);finaleDawn.step(dt);')
 rep('roadStory.reset();finaleDawn.reset();','roadStory.reset();ghostRealm.reset();finaleDawn.reset();')
 rep('window.qa={','window.qa={ghostRealm:ghostRealm.inspect,')
data=s.encode()
scripts=lambda b:re.findall(rb'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',b,re.I)
assert len(scripts(data))==len(scripts(raw))==2 and scripts(data)[0]==scripts(raw)[0]
for var in ('scoreBytes','suonaBytes'):
 get=lambda x:re.search(rb"const "+var.encode()+rb"='([^']+)'",x)[1]
 assert get(data)==get(raw)
hero=lambda b:base64.b64decode(re.search(rb'id="hero-photo"[^>]*src="data:image/jpeg;base64,([^"]+)"',b)[1],validate=True)
assert hero(raw)==hero(data) and sha(hero(data))=='6a0b116e3a49cce37cf01d866f35ec182e65c2f008fda440a18714e76b97510b'
(P/'G.html').write_bytes(data);(P/'baseline.html').write_bytes(raw);(P/'syntax.js').write_bytes(scripts(data)[1])
sw=(B/'site/preview/night-road/sw.js').read_bytes();assert sha(sw)=='2de2b9c7d33e75c2c6dc3b2e4d949537768574f720001ebcc438180c1e9e530d' and sw.count(sha(raw).encode())==1
worker=sw.replace(sha(raw).encode(),sha(data).encode())
q=P/'site/preview/night-road';q.mkdir(parents=True,exist_ok=True);(q/'index.html').write_bytes(data);(q/'sw.js').write_bytes(worker)
(P/'build.json').write_text(json.dumps({'track':track,'base':sha(raw),'G':sha(data),'C':sha(data),'sw':sha(worker),'triangle_budget':172000,'meta':meta,'engine_unchanged':True,'audio_unchanged':True},indent=2))
