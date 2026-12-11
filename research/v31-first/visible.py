import pathlib,json,math
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];visual=[]
old=json.loads(pathlib.Path('_accepted/report.json').read_text())
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),s:qa.roadStory(),n:qa.near()})')
def score(im):
 w,h=im.size;im=im.crop((int(.18*w),int(.63*h),int(.82*w),int(.97*h))).convert('RGB')
 return sum(b>r+9 and g>r+5 and b>40 for r,g,b in im.getdata())
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/K.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
  for mode in ('first','third','steady'):
   p.locator('#pause').tap();p.locator('#restart').tap()
   if mode=='third':p.locator('#perspective').tap()
   if mode=='steady':
    p.locator('#perspective').tap();p.locator('#pause').tap();p.locator('#steady').tap();p.locator('#resume').tap()
   p.evaluate('qa.camera(0,0,0,0)');p.screenshot(path=str(E/f'K-{mode}-idle.png'));rows[mode]=[]
   p.evaluate("qa.key('w',true)")
   for i in range(48):
    p.evaluate('qa.step(1)');d=read(p);rows[mode].append(d);q=old['rows']['J'][mode][i]
    for key in ('p','g','v','s','n'):
     if key=='p':
      for f in ('x','z','y','yaw','pitch','steps','meshes','triangles'):assert d[key][f]==q[key][f],(mode,i,key,f)
     else:assert d[key]==q[key],(mode,i,key)
    if i in (2,5,7):p.screenshot(path=str(E/f'K-{mode}-{i}.png'))
   p.evaluate("qa.key('w',false)")
  c.close();b.close()
 for mode in ('first','steady','third'):
  for suffix in ('idle','2','5','7'):
   n=mode+'-'+suffix;a=Image.open(pathlib.Path('_accepted')/f'V-{n}.png').convert('RGB');k=Image.open(E/f'K-{n}.png').convert('RGB')
   v=score(a);w=score(k);diff=sum(max(q)>5 for q in ImageChops.difference(a,k).getdata())
   visual.append({'view':n,'old_blue_pixels':v,'new_blue_pixels':w,'changed':diff})
   if mode=='third':assert diff==0
   else:assert w>=max(2500,v*.45),(n,v,w)
 assert not errors,errors
finally:
 (E/'report.json').write_text(json.dumps({'rows':rows,'visibility':visual,'errors':errors},ensure_ascii=False))
