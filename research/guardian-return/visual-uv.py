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
  snap('02-original')
  ev("""()=>{const {mat}=__visual;window.__originalUV=[mat.albedoTexture,mat.emissiveTexture].map(t=>[t.vScale,t.vOffset]);for(const t of [mat.albedoTexture,mat.emissiveTexture]){t.vScale=-1;t.vOffset=1;}}""")
  snap('03-uv-flip')
  ev("()=>{__visual.mat.emissiveColor=BABYLON.Color3.FromHexString('#d66a32').scale(.43704146050770415);}")
  snap('04-uv-flip-eye')
  ev('()=>{__visual.mat.emissiveColor=__visual.em.clone();}');snap('05-uv-flip-rest')
  ev("""()=>{const {mat}=__visual;[mat.albedoTexture,mat.emissiveTexture].forEach((t,i)=>{[t.vScale,t.vOffset]=__originalUV[i];});}""")
  snap('06-original-restored')
  # Local PBR adjustment, separate from UV: compare each at rest and same scene clock.
  ev('()=>{window.__originalDirect=__visual.mat.directIntensity;__visual.mat.directIntensity=1.35;}');snap('07-original-light')
  ev('()=>{const {mat}=__visual;for(const t of [mat.albedoTexture,mat.emissiveTexture]){t.vScale=-1;t.vOffset=1;}}');snap('08-flip-light')
  ev('()=>{__visual.mat.emissiveIntensity=3;__visual.mat.emissiveColor=BABYLON.Color3.FromHexString("#d66a32").scale(.43704146050770415);}')
  snap('09-flip-light-eye')
  ev('()=>{__visual.mat.emissiveColor=__visual.em.clone();}');snap('10-flip-light-rest')
  ev("""()=>{const {mat}=__visual;mat.directIntensity=__originalDirect;mat.emissiveIntensity=1;[mat.albedoTexture,mat.emissiveTexture].forEach((t,i)=>{[t.vScale,t.vOffset]=__originalUV[i];});}""")
  snap('11-original-restored')
  # Source face positions corresponding to the brightest eye-mask islands, projection only.
  anchors=ev("""()=>{const {B,s,m,c}=__visual;const p=m.getVerticesData(B.VertexBuffer.PositionKind);const vp=c.viewport.toGlobal(s.getEngine().getRenderWidth(),s.getEngine().getRenderHeight());return [875,901,891,877,904,139,101,155,104,141].map(i=>{let x=0,y=0,z=0;for(let j=0;j<3;j++){x+=p[(i*3+j)*3]/3;y+=p[(i*3+j)*3+1]/3;z+=p[(i*3+j)*3+2]/3;}const q=B.Vector3.Project(new B.Vector3(x,y,z),m.getWorldMatrix(),s.getTransformMatrix(),vp);return {face:i,local:[x,y,z],screen:q.asArray()};});}""")
  def diff(a,b):
   x=Image.open(E/(a+'.png')).convert('RGB');y=Image.open(E/(b+'.png')).convert('RGB');d=ImageChops.difference(x,y);z=d.convert('L');return {'bbox':d.getbbox(),'pixels_nonzero':sum(z.histogram()[1:]),'mean_rgb':ImageStat.Stat(d).mean}
  pairs={'flip_vs_original':('02-original','03-uv-flip'),'flip_eye':('03-uv-flip','04-uv-flip-eye'),'flip_eye_restore':('03-uv-flip','05-uv-flip-rest'),'uv_restore':('02-original','06-original-restored'),'light_original':('02-original','07-original-light'),'light_flip':('03-uv-flip','08-flip-light'),'boosted_eye':('08-flip-light','09-flip-light-eye'),'boosted_eye_restore':('08-flip-light','10-flip-light-rest'),'full_restore':('02-original','11-original-restored')}
  report={'exact_files':expected,'frames':rows,'anchors':anchors,'comparisons':{k:diff(*v) for k,v in pairs.items()},'errors':errors,'note':'Exact artifact, audit-only texture transform and local PBR settings; no runtime mutation for deployment. Inspect actual head vs foot projected anchors before adoption.'}
  (E/'report.json').write_text(json.dumps(report,indent=2));assert not errors
 finally:
  (E/'errors.json').write_text(json.dumps(errors));b.close()
