import pathlib,json,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');out={};errors=[];deltas=[]
def path(z):return 6*math.sin(.041*z)+3*math.sin(.083*z)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('baseline','candidate','return'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('baseline' if label=='return' else label)+'.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   d=p.evaluate('qa.paperSet()');r=d['records'][1];x,z=r['x'],r['z'];rows=[]
   for n,tx,tz,delta in [('horse',x,z,-1.8),('group',d['boy']['x'],d['boy']['z'],-2.8),('near',x,z,-.7),('passing',x,z,1.5)]:
    zz=tz+delta;xx=path(zz);yaw=math.atan2(tx-xx,tz-zz);p.evaluate('a=>qa.camera(...a)',[xx,zz,yaw,.06]);p.screenshot(path=str(E/f'{label}-{n}.png'));rows.append(p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary(),s:qa.roadStory(),g:qa.gait(),q:qa.quality()})'))
   # RAF interval samples, software Chromium only, no real-phone performance claim.
   samples=p.evaluate("""()=>new Promise(resolve=>{const a=[];let last=0;function f(t){if(last)a.push(t-last);last=t;if(a.length===90)resolve(a);else requestAnimationFrame(f)}requestAnimationFrame(f)})""")
   out[label]={'rows':rows,'raf':samples};c.close()
  b.close()
 for a,j,c in zip(out['baseline']['rows'],out['candidate']['rows'],out['return']['rows']):
  assert a['set']['boy']==j['set']['boy']==c['set']['boy'] and a['set']['records']==j['set']['records']==c['set']['records']
  for k in ('h','s','g','q'):assert a[k]==j[k]==c[k],k
  for k in ('x','y','z','yaw','pitch','steps'):assert a['p'][k]==j['p'][k]==c['p'][k]
 for n in ('horse','group','near','passing'):
  a,j,c=[Image.open(E/f'{k}-{n}.png').convert('RGB') for k in ('baseline','candidate','return')]
  diff=lambda x,y:sum(max(q)>5 for q in ImageChops.difference(x,y).getdata())
  deltas.append({'view':n,'changed':diff(a,j),'return':diff(a,c)})
 assert all(d['return']==0 for d in deltas) and sum(d['changed']>100 for d in deltas)>=3
 assert not errors,errors
finally:
 (E/'report.json').write_text(json.dumps({'out':out,'errors':errors,'deltas':deltas,'scope':'actual software WebGL2 A/B/A; frame samples not device performance; no production release'},ensure_ascii=False,indent=2))
