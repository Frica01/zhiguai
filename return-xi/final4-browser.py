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
  p.goto(root.as_uri()+'?genesisTest'+('&final3' if old else ''),wait_until='domcontentloaded',timeout=60000)
  p.wait_for_function('window.startupMs>0',timeout=120000)
  assert p.evaluate('THREE.REVISION')=='180'
  views=p.evaluate("""()=>{const q=hallEvidence,c=q.roadCenter,g=q.roadGround;const at=(z,dx,dy)=>[c(z)+dx,g(c(z)+dx,z)+dy,z];return {road:[at(-53,0,1.7),at(-40,0,1.05)],rocks:[at(-39,1.3,1.0),at(-36,4.7,.43)],shrine:[at(-36,1,1.15),at(-35,3.5,.75)],interior:[[0,1.68,-2.9],[0,1.55,2.3]]}}""")
  for k,v in views.items():
   p.evaluate('v=>hallEvidence.artAt(v[0],v[1])',v)
   p.screenshot(path=str(out/f'XI4-{label}-{k}.png'))
  p.evaluate('hallEvidence.xiReset()')
  ev=p.evaluate('hallEvidence.xiRoad(-46,.2,true)');assert ev['cue'] and ev['visual']['wilderness']['triggered']
  ev2=p.evaluate('hallEvidence.xiRoad(-45,.7,true)');assert ev2['cue'] is None
  birds=[x for x in ev2['visual']['wilderness']['birds'] if x['active']];assert len(birds)==5
  p.evaluate("""()=>{const a=hallEvidence.xiRoad(-45,0,true).visual.wilderness.birds[0].pos;hallEvidence.artAt([a[0]+2,a[1]+.5,a[2]-3],a)}""")
  p.screenshot(path=str(out/f'XI4-{label}-flight.png'))
  p.evaluate("""()=>{const a=hallEvidence.xiRoad(-45,0,true).visual.wilderness.birds[0].pos;hallEvidence.artAt([a[0]+4,a[1]+1.2,a[2]-9],a)}""")
  p.screenshot(path=str(out/f'XI4-{label}-flock.png'))
  off=p.evaluate('hallEvidence.xiRoad(-45,.1,false)');assert not any(x['active'] for x in off['visual']['wilderness']['birds'])
  p.evaluate('hallEvidence.xiReset()')
  before=p.evaluate('hallEvidence.report().rebirth.position')
  p.keyboard.down('w');p.evaluate('()=>{for(let i=0;i<20;i++)hallEvidence.storyTick(.05);hallEvidence.testFrame(2)}');p.keyboard.up('w')
  after=p.evaluate('hallEvidence.report().rebirth');assert math.dist(before,after['position'])>.1 and after['collisionFree']
  assert not errors and not external,(errors,external)
  states[label]={'cue':ev['cue'],'flock':birds,'motion_off':True,'movement':True};p.close()
 b.close()
def rms(a,b):return (sum(v*v for v in ImageStat.Stat(ImageChops.difference(a,b)).rms)/3)**.5
diffs={}
for k in ['road','rocks','shrine','interior','flight','flock']:
 imgs=[Image.open(out/f'XI4-{l}-{k}.png').convert('RGB').crop((85,65,760,306)) for l in ['A1','B','A2']]
 diffs[k]={'AA':rms(imgs[0],imgs[2]),'AB':rms(imgs[0],imgs[1])}
assert all(d['AA']<.5 for d in diffs.values()),diffs
assert all(diffs[k]['AB']<1 for k in ['road','rocks','interior']) and diffs['flock']['AB']>.03 and diffs['shrine']['AB']>.03,diffs
(out/'XI-browser.json').write_text(json.dumps({'pass':True,'states':states,'diffs':diffs,'renderer':'SwiftShader software WebGL'},indent=2))
print(json.dumps(diffs))
