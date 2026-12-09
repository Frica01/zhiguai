from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import json,hashlib
E=Path('guardian-visual-evidence');E.mkdir(exist_ok=True)
R=Path('_site/zhiguai')
expected={'assets/babylon-9.38.1.d7d3bb93f01d.js':'d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c','assets/boot.6645d9fdde3f.js':'6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282','assets/game.f12e74231024.js':'f12e74231024a6b3c80bc3d4004afe8c285e43ec7f72fc05e1ef90d81a5b7ed0','assets/rock.dc7460e71263.js':'dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3','index.html':'554d633fff97f8e33d2bf8e41ed456107c56d5c47958a759770bb3ef28c1469c','manifest.json':'3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92','sw.js':'4f8d392fe828786a595beace2c32d524ca8c7ce22945e329ee074066e3a49a05'}
assert {p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in R.rglob('*') if p.is_file()}==expected
rows={};errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 pg=b.new_page(viewport={'width':1280,'height':720},has_touch=True)
 pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.goto('http://127.0.0.1:8777/zhiguai/?qa=1',wait_until='load')
  pg.wait_for_function('window.qa');pg.evaluate('qa.stop()');pg.locator('#modalGo').click();pg.evaluate('for(let i=0;i<130;i++)qa.step(.05)')
  pg.wait_for_function('qa.inspect().moonWild.guardian.textureReady')
  assert pg.evaluate('qa.inspect().webgl')>=2
  pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,m=s.getMeshByName('MET1979.438 hybrid ceramic'),c=s.activeCamera;window.__visual={B,s,m,c,mat:m.material,original:m.material.albedoTexture,em:m.material.emissiveColor.clone(),pos:c.position.clone(),target:c.target.clone(),alpha:c.alpha,beta:c.beta,radius:c.radius,limit:c.lowerRadiusLimit};}""")
  def ev(x):return pg.evaluate(x)
  def snap(name):
   ev('qa.draw()')
   pg.screenshot(path=str(E/(name+'.png')))
   rows[name]=ev("""()=>{const {s,m,c}=__visual,b=m.getBoundingInfo().boundingBox;return {camera:c.position.asArray(),target:c.target.asArray(),player:qa.inspect().player,clock:qa.inspect().moonWild.clock,triangles:qa.inspect().triangles,material:m.material.getClassName(),emissive:m.material.emissiveColor.asArray(),bounds:[b.minimumWorld.asArray(),b.maximumWorld.asArray()],rightHanded:s.useRightHandedSystem}}""")
   (E/'frames.json').write_text(json.dumps(rows,indent=2))
  snap('01-default')
  ev("""()=>{const {B,m,c}=__visual;c.lowerRadiusLimit=1.2;c.setTarget(m.parent.position.add(new B.Vector3(0,.64,0)));c.setPosition(c.target.add(new B.Vector3(-1.8,.55,1.8)));}""")
  snap('02-photo-side-original')
  ev('()=>{__visual.mat.unlit=true;}');snap('03-photo-side-unlit')
  ev('()=>{__visual.mat.unlit=false;}');snap('04-photo-side-restored')
  # Fixed photo-side camera and time: isolate glow from crow and other world movement.
  ev("()=>{__visual.mat.emissiveColor=BABYLON.Color3.FromHexString('#d66a32').scale(.43704146050770415);}");snap('05-fixed-eye-gust')
  ev('()=>{__visual.mat.emissiveColor=__visual.em.clone();}');snap('06-fixed-eye-restored')
  ev("""()=>{const {B,s,mat,original,m}=__visual;const t=new B.StandardMaterial('audit ceramic',s);t.diffuseTexture=original;t.diffuseColor=B.Color3.White();t.ambientColor=new B.Color3(.45,.45,.45);t.specularColor=new B.Color3(.06,.06,.06);t.emissiveTexture=mat.emissiveTexture;t.emissiveColor=mat.emissiveColor.clone();m.material=t;__visual.trial=t;}""")
  snap('07-standard-ceramic')
  ev("()=>{__visual.trial.emissiveColor=BABYLON.Color3.FromHexString('#d66a32').scale(.43704146050770415);}");snap('08-standard-eye')
  ev('()=>{__visual.m.material=__visual.mat;}');snap('09-original-restored')
  def diff(a,b):
   x=Image.open(E/(a+'.png')).convert('RGB');y=Image.open(E/(b+'.png')).convert('RGB');d=ImageChops.difference(x,y);z=d.convert('L');return {'bbox':d.getbbox(),'pixels_nonzero':sum(z.histogram()[1:]),'mean_rgb':ImageStat.Stat(d).mean}
  report={'exact_files':expected,'frames':rows,'comparisons':{'unlit_vs_original':diff('02-photo-side-original','03-photo-side-unlit'),'original_restoration':diff('02-photo-side-original','04-photo-side-restored'),'fixed_eye':diff('04-photo-side-restored','05-fixed-eye-gust'),'fixed_eye_restoration':diff('04-photo-side-restored','06-fixed-eye-restored'),'standard_vs_original':diff('04-photo-side-restored','07-standard-ceramic'),'standard_eye':diff('07-standard-ceramic','08-standard-eye'),'final_restoration':diff('04-photo-side-restored','09-original-restored')},'errors':errors,'note':'Exact candidate, audit-only transient material comparisons; no production mutation or adoption.'}
  (E/'report.json').write_text(json.dumps(report,indent=2));assert not errors
 finally:
  (E/'errors.json').write_text(json.dumps(errors));b.close()
