import pathlib,hashlib,json,re,base64
P=pathlib.Path('evidence');P.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={'base':(16649126438,49049933840,'3f9f177af7caf51f1d0e6987885adeb7e182334ae64741e0ba99eff68f875292','2de2b9c7d33e75c2c6dc3b2e4d949537768574f720001ebcc438180c1e9e530d'),'procession':(16650637488,49053483984,'9a70d69f8a6f0eea8133fea7f79193af53e002aa3213bf10dec0058e6ea5bb93','15491a05cfe09ba66afccdd826de732fd2ef405e3e4ada78c1ee1de7fb944b92'),'realm':(16657108383,49068746625,'6b3a74e7c16cb62088e4f974ea71f55e22a0e2f82d109c3969ff73306ba1281d','447b986f89a3bf5f91a602c6c2f49bbab125dfb5afe349f6a2a997050da3fdee')}
data={};receipts={}
for k,(aid,run,h,w) in inputs.items():
 d=pathlib.Path('_'+k);b=json.loads((d/'build.json').read_text());raw=(d/'G.html').read_bytes();sw=(d/'site/preview/night-road/sw.js').read_bytes()
 assert sha(raw)==b['G']==b['C']==h and sha(sw)==b['sw']==w and raw==(d/'site/preview/night-road/index.html').read_bytes()
 if k!='base':
  r=json.loads((d/'evolution-report.json').read_text());assert r['pass'] and not r['errors'] and b['base']==inputs['base'][2]
  if k=='realm':
   f=json.loads((d/'finale-report.json').read_text());assert f['pass'] and not f['errors'] and r['worldLocks']['baseline']==r['worldLocks']['G'] and r['doorExit']['baseline']==r['doorExit']['G']
  for n,v in r['frames'].items():assert sha((d/(n+'.png')).read_bytes())==v['sha']
 data[k]=raw.decode();receipts[k]={'artifact':aid,'run':run,'G':h,'sw':w}
base,proc,realm=[data[k] for k in ('base','procession','realm')]
marker='// Original four tall paper-umbrella shades.'
a=realm.index('// Same physical world;');b=realm.index(marker,a);module=realm[a:b]
assert module.rstrip()==(pathlib.Path(__file__).parent/'realm.js').read_text().rstrip()
def rep(s,a,b):
 assert s.count(a)==1,(a[:80],s.count(a));return s.replace(a,b,1)
pairs=[('roadStory.step(dt);finaleDawn.step(dt);','roadStory.step(dt);ghostRealm.step(dt);finaleDawn.step(dt);'),('roadStory.reset();finaleDawn.reset();','roadStory.reset();ghostRealm.reset();finaleDawn.reset();'),('window.qa={','window.qa={ghostRealm:ghostRealm.inspect,')]
q=rep(base,marker,module+marker)
s=rep(proc,'// Original spectral procession:',module+'// Original spectral procession:')
for a,b in pairs:q=rep(q,a,b);s=rep(s,a,b)
assert q==realm
raw=s.encode();assert sha(raw)=='cf389326a994e28942211b3e61056c090e0855876cdc77bf8b65639b562a85ee'
scripts=lambda x:re.findall(rb'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',x,re.I)
assert len(scripts(raw))==2 and scripts(raw)[0]==scripts(base.encode())[0]
for var in ('scoreBytes','suonaBytes'):
 get=lambda x:re.search(rb"const "+var.encode()+rb"='([^']+)'",x)[1]
 assert get(raw)==get(base.encode())
hero=lambda b:base64.b64decode(re.search(rb'id="hero-photo"[^>]*src="data:image/jpeg;base64,([^"]+)"',b)[1],validate=True)
assert hero(raw)==hero(base.encode()) and sha(hero(raw))=='6a0b116e3a49cce37cf01d866f35ec182e65c2f008fda440a18714e76b97510b'
sw=pathlib.Path('_base/site/preview/night-road/sw.js').read_bytes()
assert sw.count(sha(base.encode()).encode())==1
worker=sw.replace(sha(base.encode()).encode(),sha(raw).encode());assert sha(worker)=='26d6c620c236928f804489c5b0f1d22d1ecd5ec703ad9e250c94f4571eee1e17'
(P/'G.html').write_bytes(raw);(P/'baseline.html').write_bytes(base.encode());(P/'syntax.js').write_bytes(scripts(raw)[1])
for root in ('site','live'):
 q=P/root/'preview/night-road';q.mkdir(parents=True,exist_ok=True);(q/'index.html').write_bytes(raw);(q/'sw.js').write_bytes(worker)
(P/'build.json').write_text(json.dumps({'track':'all','base':sha(base.encode()),'G':sha(raw),'C':sha(raw),'sw':sha(worker),'inputs':receipts,'expected_triangles':157116,'triangle_budget':172000,'meta':{'hero':{'portrait_sha':sha(hero(raw))},'retiredTriangles':16000},'engine_unchanged':True,'audio_unchanged':True},indent=2))
