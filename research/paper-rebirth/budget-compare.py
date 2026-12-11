import pathlib,json,math,statistics
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
D=pathlib.Path('evidence');A=pathlib.Path('_lod');prior=json.loads((A/'report.json').read_text());rows={};errors=[];deltas=[];motion=[];budget=[]
def path(z):return 6*math.sin(.041*z)+3*math.sin(.083*z)
def cam(p,xx,zz,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[xx,zz,yaw,pitch])
def read(p):return p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary(),s:qa.roadStory(),g:qa.gait(),q:qa.quality(),v:qa.perspective()})')
def capture(p,label,n):p.screenshot(path=str(D/f'{label}-{n}.png'))
def pix(a,b):return sum(q!=(0,0,0) for q in ImageChops.difference(a,b).getdata())
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  # G first; sample actual affected mound coordinates, then matched baseline.
  for label in ('G','L'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+label+'.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   if label=='G':
    budget=p.evaluate('qa.moundBudget()');assert len(budget)==15 and all(x['before']-x['after']==x['zero']+x['tiny'] and x['maxCrossSq']<1e-24 for x in budget)
   removed=sum(x['zero']+x['tiny'] for x in budget);assert removed>=330
   pos=p.evaluate('qa.paperSet()');horse=pos['records'][1];boy=pos['boy'];hx,hy,hz=p.evaluate('qa.mortuary().center')
   views=[]
   for n,tx,tz,delta in [('horse',horse['x'],horse['z'],-1.8),('group',boy['x'],boy['z'],-2.8),('near',horse['x'],horse['z'],-.7),('passing',horse['x'],horse['z'],1.5)]:
    zz=tz+delta;xx=path(zz);views.append((n,xx,zz,math.atan2(tx-xx,tz-zz),.06))
   for i,m in enumerate(budget):
    x,y,z=m['position'];views.append((f'mound-{i:02}',x,z-2.6,0,.14))
   views.extend([('start',0,0,0,0),('road',path(48),48,0,0),('hall',hx,106.8,0,-.04)])
   rows[label]=[]
   for n,x,z,yaw,pitch in views:
    cam(p,x,z,yaw,pitch);capture(p,label,n);d=read(p);rows[label].append({'name':n,**d});assert d['p']['triangles']==172330-(removed if label=='G' else 0)
   cam(p,0,0);p.evaluate("qa.key('w',true)");arr=[]
   for i in range(24):p.evaluate('qa.step(1)');d=read(p);arr.append({k:d['p'][k] for k in ('x','y','z','steps','yaw','pitch')})
   p.evaluate("qa.key('w',false)");motion.append(arr)
   c.close()
  b.close()
 for a,g in zip(rows['L'],rows['G']):
  n=a['name'];assert n==g['name']
  for k in ('set','h','s','g','v'):assert a[k]==g[k],(n,k)
  for k in ('x','y','z','steps','yaw','pitch','meshes','activeMeshes','renderWidth','renderHeight'):assert a['p'][k]==g['p'][k],(n,k)
  for k in ('choice','auto','ratio','pixels','width','height'):assert a['q'][k]==g['q'][k],(n,k)
  l=Image.open(D/f'L-{n}.png').convert('RGB');q=Image.open(D/f'G-{n}.png').convert('RGB');changed=pix(l,q);deltas.append({'view':n,'changed':changed});assert changed==0,(n,changed)
 assert motion[0]==motion[1] and not errors
 assert rows['G'][0]['p']['triangles']<=172000
finally:
 (D/'report.json').write_text(json.dumps({'rows':rows,'budget':budget,'deltas':deltas,'motion':motion,'errors':errors,'scope':'paired fixed camera exact pixel identity for degenerate-index budget recovery; no production release'},ensure_ascii=False,indent=2))
