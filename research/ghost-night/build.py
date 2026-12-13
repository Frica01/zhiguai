import pathlib,sys,re,hashlib,base64,json,io
from PIL import Image,ImageFilter
P=pathlib.Path('evidence');P.mkdir(exist_ok=True)
B=pathlib.Path('_base');raw=(B/'G.html').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='44b004a02c50853284998184a3767af20877a56c19052ed53e2e0f4c137c3273'
s=raw.decode();track=sys.argv[1];assert track in ('avatar','hero','horse','grave','parade','environment','all')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)
def includes(k):return track in (k,'all')
def insert_file(name):return (pathlib.Path(__file__).parent/name).read_text()
meta={}
if track=='avatar':
 # Original texture derivative, not hallucinated embroidery or new geometry.
 m=re.search(r'const l2data=(\{[^\n]+\});',s);assert m
 d=json.loads(m[1]);old=base64.b64decode(d['texture'],validate=True)
 im=Image.open(io.BytesIO(old));im.load();assert im.size==(2048,1024)
 out=io.BytesIO();im.convert('RGB').filter(ImageFilter.UnsharpMask(radius=1.15,percent=105,threshold=3)).save(out,format='PNG')
 new=out.getvalue();assert sha(new)!=sha(old)
 rep(d['texture'],base64.b64encode(new).decode())
 rep('l2mat.albedoTexture.wrapU=l2mat.albedoTexture.wrapV=B.Texture.CLAMP_ADDRESSMODE;', 'l2mat.albedoTexture.wrapU=l2mat.albedoTexture.wrapV=B.Texture.CLAMP_ADDRESSMODE;l2mat.albedoTexture.anisotropicFilteringLevel=8;l2mat.emissiveTexture=l2mat.albedoTexture;l2mat.emissiveColor=new B.Color3(.19,.21,.24);')
 rep('textureSize:l2mat.albedoTexture.getSize(),','textureSize:l2mat.albedoTexture.getSize(),anisotropy:l2mat.albedoTexture.anisotropicFilteringLevel,')
 meta['avatar']={'original':sha(old),'derived':sha(new),'size':im.size,'method':'unsharp 1.15/105/3; anisotropy 8; restrained texture-modulated local fill; original UV and geometry'}
if includes('hero'):
 from hero_patch import apply
 s,meta['hero']=apply(s,P)
if includes('horse'):
 # Animation energy decoupled from near-only sound activation, preserve near gating.
 rep("const d=Math.hypot(px-horseRig.x,pz-horseRig.z),target=d<5.1&&!document.hidden?(reduced()?.22:1):0;","const d=Math.hypot(px-horseRig.x,pz-horseRig.z),near=d<5.1&&!document.hidden,target=document.hidden?0:(reduced()?.22:1);")
 rep('active=target>0;impact*=','active=near;impact*=')
 rep('contactPhase=active?energy*Math.max','contactPhase=energy>0?energy*Math.max')
 # Far updates amortized at 10Hz; continuous phase, near full rate.
 rep('let clock=0,energy=0,bursts=0,','let horseUpdateDebt=0;let clock=0,energy=0,bursts=0,')
 rep('peak=Math.max(peak,energy);\n for(const p of horseParts)','peak=Math.max(peak,energy);\n horseUpdateDebt+=dt;if(d>12&&horseUpdateDebt<.099)return;horseUpdateDebt=0;\n for(const p of horseParts)')
 rep('function motionReset(){clock=0;','function motionReset(){horseUpdateDebt=0;clock=0;')
if includes('grave'):
 rep("const graveButton=document.getElementById('grave-talk');let graveActive=null,graveReply=null;", "const graveButton=document.getElementById('grave-talk');let graveActive=null,graveReply=null;\n"+insert_file('grave.js'))
 rep("graveButton.hidden=!graveActive;}","graveButton.hidden=!graveActive;ghostPortrait.sync();}")
 rep("notify(graveReply.text)};","ghostPortrait.show(graveActive,graveReply.text)};")
 rep('graveReply=null;restCount=0;','graveReply=null;ghostPortrait.hide();restCount=0;')
 rep('window.qa={','window.qa={ghostPortrait:ghostPortrait.inspect,')
if track in ('parade','environment','all'):
 rep("const graveButton=document.getElementById('grave-talk');",""+insert_file('parade.js')+"\nconst graveButton=document.getElementById('grave-talk');")
 rep('paperSet.motionStep(dt,x,z);','ghostParade.step(dt);paperSet.motionStep(dt,x,z);')
 rep('finaleDawn.reset();festival.reset();','finaleDawn.reset();ghostParade.reset();festival.reset();')
 rep('if(v){paperSet.stopVoice();suona?.stop();}','if(v){ghostParade.stopSound();paperSet.stopVoice();suona?.stop();}')
 rep('restCount++;paperSet.stopVoice();','restCount++;ghostParade.stopSound();paperSet.stopVoice();')
 rep('window.qa={','window.qa={ghostParade:ghostParade.inspect,')
if includes('environment'):
 # Dependency only on parade pulse API; leave ordinary lighting unchanged when pulse=0.
 rep('ghostParade.step(dt);paperSet.motionStep(dt,x,z);','ghostParade.step(dt);ghostWeather();paperSet.motionStep(dt,x,z);')
 rep('const graveButton=document.getElementById(\'grave-talk\');',insert_file('environment.js')+"\nconst graveButton=document.getElementById('grave-talk');")
 rep('window.qa={','window.qa={ghostWeather:ghostWeatherInfo,')
data=s.encode()
scripts=lambda b:re.findall(rb'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',b,re.I)
assert len(scripts(data))==len(scripts(raw))==2 and scripts(data)[0]==scripts(raw)[0]
for var in ('scoreBytes','suonaBytes'):
 get=lambda x:re.search(rb"const "+var.encode()+rb"='([^']+)'",x)[1]
 assert get(data)==get(raw)
(P/'G.html').write_bytes(data);(P/'baseline.html').write_bytes(raw);(P/'syntax.js').write_bytes(scripts(data)[1])
sw=(B/'site/preview/night-road/sw.js').read_bytes()
assert sha(sw)=='ef4ad3910de81c3deca0a3d9f3da6e61dd7cd98613d68b38dad075a8558b53aa' and sw.count(sha(raw).encode())==1
worker=sw.replace(sha(raw).encode(),sha(data).encode())
for root in ('site','live'):
 q=P/root/'preview/night-road';q.mkdir(parents=True,exist_ok=True);(q/'index.html').write_bytes(data);(q/'sw.js').write_bytes(worker)
(P/'build.json').write_text(json.dumps({'track':track,'base':sha(raw),'G':sha(data),'C':sha(data),'sw':sha(worker),'triangle_budget':172000,'engine_unchanged':True,'audio_unchanged':True,'meta':meta},indent=2))
