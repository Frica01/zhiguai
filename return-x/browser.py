from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import json,statistics,math
root=Path('_site/preview/return-x').resolve();out=Path('preview-evidence')
results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for label,old in [('A1',True),('B',False),('A2',True)]:
  page=b.new_page(viewport={'width':844,'height':390},device_scale_factor=1);errors=[];external=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.goto((root/'index.html').as_uri()+'?genesisTest'+('&return8' if old else ''),timeout=60000,wait_until='domcontentloaded')
  page.wait_for_function('window.startupMs>0',timeout=120000)
  assert page.evaluate('THREE.REVISION')=='180'
  views=page.evaluate('''()=>{const q=hallEvidence,c=q.roadCenter,g=q.roadGround;const at=(z,dx,dy)=>[c(z)+dx,g(c(z)+dx,z)+dy,z];return {road:[at(-53,0,1.7),at(-40,0,1.05)],rocks:[at(-39,1.3,1.0),at(-36,4.7,.43)],trees:[at(-30,-1.0,1.8),at(-24.75,7,3.1)],interior:[[0,1.68,-2.9],[0,1.55,2.3]]};}''')
  result={}
  for key,(pos,target) in views.items():
   stats=page.evaluate('v=>hallEvidence.artAt(v[0],v[1])',[pos,target])
   page.screenshot(path=str(out/f'X-{label}-{key}.png'),timeout=45000)
   assert stats['triangles']>1000 and stats['drawCalls']>0,stats
   result[key]=stats
  page.evaluate('hallEvidence.view(4)')
  times=[page.evaluate('hallEvidence.measureGPU(2)') for _ in range(6)]
  assert all(v['error']==0 and v['syncWallMs']>=0 for v in times),times
  before=page.evaluate('hallEvidence.report().rebirth.position')
  page.keyboard.down('w')
  page.evaluate('()=>{for(let i=0;i<20;i++)hallEvidence.storyTick(.05);hallEvidence.testFrame(2);}')
  page.keyboard.up('w')
  after=page.evaluate('hallEvidence.report().rebirth')
  assert math.dist(before,after['position'])>.1 and after['collisionFree'],after
  assert not errors and not external,(errors,external)
  result.update(times=times,position_before=before,position_after=after['position'],report=page.evaluate('hallEvidence.report()'),errors=errors,external=external)
  results[label]=result
  (out/'X-browser.json').write_text(json.dumps({'states':results,'pass':False},ensure_ascii=False,indent=2))
  page.close()
 b.close()
diffs={}
for key in ['road','rocks','trees','interior']:
 a=Image.open(out/f'X-A1-{key}.png').convert('RGB');a2=Image.open(out/f'X-A2-{key}.png').convert('RGB');bb=Image.open(out/f'X-B-{key}.png').convert('RGB')
 box=(85,65,760,306);a=a.crop(box);a2=a2.crop(box);bb=bb.crop(box)
 def rms(x,y):return (sum(v*v for v in ImageStat.Stat(ImageChops.difference(x,y)).rms)/3)**.5
 diffs[key]={'AA_rms':rms(a,a2),'AB_rms':rms(a,bb)}
 assert diffs[key]['AA_rms']<.5,(key,diffs[key])
assert diffs['interior']['AB_rms']<1.0,diffs
assert diffs['road']['AB_rms']>.25 and diffs['trees']['AB_rms']>.25,diffs
(out/'X-browser.json').write_text(json.dumps({'states':results,'diffs':diffs,'pass':True,'timing':'software WebGL sync-wall and optional disjoint timer; not hardware phone FPS'},ensure_ascii=False,indent=2))
print(json.dumps(diffs))
