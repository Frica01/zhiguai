import pathlib,json,statistics
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};errors=[];deltas=[]
old=json.loads(pathlib.Path('_base/final-report.json').read_text());assert not old['errors'] and len(old['flight'])==41
def read(p):return p.evaluate('()=>({p:qa.inspect(),f:qa.festival(),hall:qa.mortuary(),story:qa.roadStory(),gate:qa.gateArt()})')
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('F','L','F2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/'+('F' if label=='F2' else label)+'.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();h=read(p)['hall'];hx,hy,hz=h['center'];bound,op=h['extra']['coffins'][1:];rows[label]=[]
   for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('floor',hx,107,0,.95),('red',bound['x']+.95,106.6,-.34,.30),('ajar',op['x']-.95,106.25,.15,.28)]:
    p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch]);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
    assert d['p']['elapsed']==0 and d['p']['meshes']==421 and d['p']['triangles']==167666
   c.close()
  browser.close()
 for i,name in enumerate(('wide','floor','red','ajar')):
  a,b,c=[rows[k][i] for k in ('F','L','F2')]
  for k in ('f','hall','story','gate'):assert a[k]==b[k]==c[k],k
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('F','L','F2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(q['changed']>1000 and q['return_changed']==0 for q in deltas),deltas
 # Fixed floor camera, selected pixels where original brick is visibly overbright; no HUD.
 a,b=[Image.open(E/f'{k}-floor.png').convert('RGB') for k in ('F','L')]
 A=list(a.getdata());B=list(b.getdata());ix=[i for i,q in enumerate(A) if 100<=i//844<270 and 430<=i%844<820 and min(q)>220]
 assert len(ix)>1000
 def measure(px):
  y=[.2126*px[i][0]+.7152*px[i][1]+.0722*px[i][2] for i in ix];return {'mean':statistics.mean(y),'std':statistics.pstdev(y),'pixels':len(y)}
 tone={'F':measure(A),'L':measure(B)}
 assert 32<=tone['L']['mean']<=115 and tone['L']['std']>2 and tone['F']['mean']-tone['L']['mean']>100,tone
 assert not errors,errors
finally:
 (E/'floor-report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'tone':locals().get('tone'),'errors':errors},indent=2))
