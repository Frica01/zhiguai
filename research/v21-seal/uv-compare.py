import pathlib,json,hashlib
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};errors=[]
old=json.loads(pathlib.Path('_accepted/seal-report.json').read_text());assert old['orders']==[['tablet','seal'],['seal','tablet']] and not old['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),f:qa.festival(),hall:qa.mortuary()})')
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('S','T','S2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('S' if label=='S2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   h=read(p)['hall'];x,z=h['seal']['sensor']
   p.evaluate('a=>qa.camera(...a)',[x,z,0,.55]);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
   d=read(p);assert d['p']['elapsed']==0 and d['hall']['target']=='seal'
   p.locator('#hall-inspect').tap();d=read(p);assert d['hall']['sealObserved'] and not d['hall']['linked']
   rows[label]=d;p.screenshot(path=str(E/f'{label}-seal.png'))
   c.close()
  browser.close()
 for k in ('hall','story','g','v','f'):assert rows['S'][k]==rows['T'][k]==rows['S2'][k],k
 def im(label):return Image.open(E/f'{label}-seal.png').convert('RGB').crop((360,170,480,288))
 diff=lambda a,b:sum(1 for p in ImageChops.difference(a,b).getdata() if max(p)>5)
 changed=diff(im('S'),im('T'));ret=diff(im('S'),im('S2'));assert changed>50 and ret==0
 assert not errors,errors
finally:
 (E/'uv-report.json').write_text(json.dumps({'rows':rows,'errors':errors,'changed':locals().get('changed'),'return_changed':locals().get('ret')},indent=2))
