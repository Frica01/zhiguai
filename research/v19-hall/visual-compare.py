import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};errors=[];images={};audio={};deltas=[]
ref=json.loads(pathlib.Path('_verified/hall-report.json').read_text())
assert len(ref['rows'])==135 and not ref['errors'] and ref['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
def read(p):return p.evaluate('()=>({p:qa.inspect(),v:qa.perspective(),g:qa.gait(),event:qa.visitors(),hall:qa.mortuary()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('Y','Z','Y2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('Y' if label=='Y2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()')
   d=read(p);h=d['hall'];hx,hy,hz=h['center'];ax,ay,az=h['tablet'];cx,cy,cz=h['coffin']
   assert d['p']['meshes']==204 and d['p']['triangles']==149724 and h['meshes']==30 and h['triangles']==350
   assert h['obstacles']==ref['rows'][0]['hall']['obstacles'] and h['bounds']==ref['rows'][0]['hall']['bounds']
   if label=='Z':assert len(h['materials'])==3 and all(m['shared'] and m['ready'] for m in h['materials'])
   audio[label]=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
   assert audio[label]==ref['audio_sha256']
   rows[label]=[]
   for name,x,z,yaw,pitch in [('gate',hx,95,0,0),('entry',hx,104.7,0,0),('coffin',cx,106.5,0,.13),('tablet',ax,az-1.25,0,.1),('rear',hx,108.1,0,0)]:
    cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<5;i++)qa.render()}')
    d=read(p);rows[label].append({'name':name,'state':d})
    file=E/f'{label}-{name}.png';p.screenshot(path=str(file));images[(label,name)]=Image.open(file).convert('RGB').crop((100,60,744,340))
   if label=='Z':
    cam(p,ax,az-1.25,0,.1);p.locator('#hall-inspect').tap();assert read(p)['hall']['observed'] and p.locator('#hall-clue').is_visible()
    p.screenshot(path=str(E/'Z-clue.png'))
   c.close()
  browser.close()
 for a,b,c in zip(rows['Y'],rows['Z'],rows['Y2']):
  assert a['name']==b['name']==c['name']
  for k in ('v','g','event'):assert a['state'][k]==b['state'][k]==c['state'][k]
  for k in ('x','z','yaw','pitch','meshes','triangles'):assert a['state']['p'][k]==b['state']['p'][k]==c['state']['p'][k]
  name=a['name'];diff=lambda x,y:sum(1 for px in ImageChops.difference(images[(x,name)],images[(y,name)]).getdata() if max(px)>5)
  deltas.append({'view':name,'changed':diff('Y','Z'),'return_changed':diff('Y','Y2')})
 assert all(d['changed']>500 and d['changed']>d['return_changed']*2 for d in deltas if d['view'] in ('entry','rear','coffin'))
 assert not errors,errors
finally:
 (E/'visual-report.json').write_text(json.dumps({'rows':rows,'audio_sha256':audio,'errors':errors,'deltas':deltas,'scope':'exact Y and local material-only Z fixed-camera visual comparison; reuse prior successful interaction CI'},indent=2))
