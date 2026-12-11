import pathlib,json,math,statistics
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
D=pathlib.Path('evidence');A=pathlib.Path('_ab');old=json.loads((A/'report.json').read_text());rows=[];errors=[];deltas=[];raf=[]
def path(z):return 6*math.sin(.041*z)+3*math.sin(.083*z)
def diff(a,b):return sum(max(q)>5 for q in ImageChops.difference(a,b).getdata())
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8769/L.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
  p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();p.wait_for_function('qa.mortuary().extra.scare.audioReady')
  d=p.evaluate('qa.paperSet()');r=d['records'][1];x,z=r['x'],r['z']
  for i,(n,tx,tz,delta) in enumerate([('horse',x,z,-1.8),('group',d['boy']['x'],d['boy']['z'],-2.8),('near',x,z,-.7),('passing',x,z,1.5)]):
   zz=tz+delta;xx=path(zz);yaw=math.atan2(tx-xx,tz-zz);p.evaluate('a=>qa.camera(...a)',[xx,zz,yaw,.06]);p.screenshot(path=str(D/f'L-{n}.png'))
   d=p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary(),s:qa.roadStory(),g:qa.gait(),q:qa.quality()})');rows.append(d);q=old['out']['candidate']['rows'][i]
   assert d['set']['records']==q['set']['records'] and d['set']['boy']==q['set']['boy']
   for k in ('h','s','g'):assert d[k]==q[k],k
   for k in ('x','y','z','yaw','pitch','steps','meshes'):assert d['p'][k]==q['p'][k],k
   for k in ('choice','auto','ratio','pixels','width','height'):assert d['q'][k]==q['q'][k],k
   assert d['p']['triangles']==172330
   a,h,l=[Image.open(pth).convert('RGB') for pth in (A/f'baseline-{n}.png',A/f'candidate-{n}.png',D/f'L-{n}.png')]
   deltas.append({'view':n,'master_vs_old':diff(h,a),'lod_vs_old':diff(l,a),'lod_vs_master':diff(l,h)})
  raf=p.evaluate("""()=>new Promise(resolve=>{const a=[];let last=0;function f(t){if(last)a.push(t-last);last=t;if(a.length===90)resolve(a);else requestAnimationFrame(f)}requestAnimationFrame(f)})""")
  assert len(raf)==90 and not errors
  c.close();b.close()
finally:
 (D/'report.json').write_text(json.dumps({'rows':rows,'errors':errors,'deltas':deltas,'raf':raf,'scope':'447-triangle LOD only; reuse previous fixed-camera screenshots, no repeated baseline or master tests, research over original budget'},ensure_ascii=False,indent=2))
