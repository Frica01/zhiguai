from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import json,math
out=Path('preview-evidence'); root=Path('_site/preview/return-xi/index.html').resolve()
states={}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for label,old in [('A1',True),('B',False),('A2',True)]:
  p=b.new_page(viewport={'width':844,'height':390},device_scale_factor=1);errors=[];external=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  p.goto(root.as_uri()+'?genesisTest'+('&returnX' if old else ''),wait_until='domcontentloaded',timeout=60000)
  p.wait_for_function('window.startupMs>0',timeout=120000)
  assert p.evaluate('THREE.REVISION')=='180'
  views=p.evaluate("""()=>{const q=hallEvidence,c=q.roadCenter,g=q.roadGround;const at=(z,dx,dy)=>[c(z)+dx,g(c(z)+dx,z)+dy,z];return {road:[at(-53,0,1.7),at(-40,0,1.05)],rocks:[at(-39,1.3,1.0),at(-36,4.7,.43)],trees:[at(-30,-1,1.8),at(-24.75,7,3.1)],interior:[[0,1.68,-2.9],[0,1.55,2.3]]}}""")
  for k,v in views.items():
   p.evaluate('v=>hallEvidence.artAt(v[0],v[1])',v)
   p.screenshot(path=str(out/f'XI-{label}-{k}.png'))
  state={}
  if not old:
   p.evaluate('v=>hallEvidence.artAt(v[0],v[1])',views['road'])
   state=p.evaluate('returnXI.report()');assert state['fog']==6 and state['birds']==2
   p.evaluate('returnXI.advance(1.2)')
   p.evaluate('v=>hallEvidence.artAt(v[0],v[1])',views['road'])
   p.screenshot(path=str(out/'XI-flight.png'))
  before=p.evaluate('hallEvidence.report().rebirth.position')
  p.keyboard.down('w');p.evaluate('()=>{for(let i=0;i<20;i++)hallEvidence.storyTick(.05);hallEvidence.testFrame(2)}');p.keyboard.up('w')
  after=p.evaluate('hallEvidence.report().rebirth');assert math.dist(before,after['position'])>.1 and after['collisionFree']
  assert not errors and not external,(errors,external)
  states[label]=state;p.close()
 b.close()
def rms(a,b):
 return (sum(v*v for v in ImageStat.Stat(ImageChops.difference(a,b)).rms)/3)**.5
diffs={}
for k in ['road','rocks','trees','interior']:
 imgs=[Image.open(out/f'XI-{l}-{k}.png').convert('RGB').crop((85,65,760,306)) for l in ['A1','B','A2']]
 diffs[k]={'AA':rms(imgs[0],imgs[2]),'AB':rms(imgs[0],imgs[1])}
assert all(d['AA']<.5 for d in diffs.values()),diffs
assert diffs['interior']['AB']<1 and max(diffs[k]['AB'] for k in ['road','rocks','trees'])>.25,diffs
(out/'XI-browser.json').write_text(json.dumps({'pass':True,'states':states,'diffs':diffs,'renderer':'SwiftShader software WebGL'},indent=2))
print(json.dumps(diffs))
