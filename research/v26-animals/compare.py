import pathlib,json,math,wave,struct
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};audio={};errors=[]
def read(p):return p.evaluate('()=>({p:qa.inspect(),hall:qa.mortuary(),f:qa.festival()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for kind in ('cat','mouse','bat'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/A.html?scare='+kind,wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   d=read(p);op=d['hall']['extra']['coffins'][2];assert d['hall']['extra']['scare']['variant']==kind
   assert d['p']['meshes']<=500 and d['p']['triangles']<=180000
   pcm=p.evaluate('k=>qa.animalPCM(k)',kind);peak=max(map(abs,pcm));rms=math.sqrt(sum(q*q for q in pcm)/len(pcm));assert 0<peak<.86 and .005<rms<.3
   audio[kind]={'samples':len(pcm),'rate':24000,'peak':peak,'rms':rms}
   with wave.open(str(E/(kind+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(struct.pack('<'+'h'*len(pcm),*[round(q*32767) for q in pcm]))
   cam(p,op['x']-.95,106.25,.15,.28);p.keyboard.down('w')
   for i in range(30):
    step(p,1);d=read(p)
    if d['hall']['extra']['scare']['events']:break
   p.keyboard.up('w');sc=read(p)['hall']['extra']['scare'];assert len(sc['events'])==1 and sc['events'][0]['kind']==kind and sc['events'][0]['audio']
   rows[kind]=[sc];p.screenshot(path=str(E/(kind+'-emerge.png')))
   for i in range(52):
    step(p,1);sc=read(p)['hall']['extra']['scare'];rows[kind].append(sc);assert len(sc['events'])==1
    if i in (4,11):p.screenshot(path=str(E/(kind+'-natural-'+str(i)+'.png')))
    if kind!='bat' and i in (15,24) and sc['runner']['active']:
     x,y,z=sc['runner']['position'];cam(p,x-.55,z-1.25,.25,.80);p.screenshot(path=str(E/(kind+'-detail-'+str(i)+'.png')))
   assert not (rows[kind][-1]['active'] if kind=='bat' else rows[kind][-1]['runner']['active'])
   if kind!='bat':
    active=[q['runner'] for q in rows[kind] if q['runner']['active']];assert len(active)>20 and active[-1]['position'][2]<active[0]['position'][2]-2 and len({tuple(q['legs']) for q in active})>10
   p.locator('#pause').tap();p.locator('#restart').tap();assert not read(p)['hall']['extra']['scare']['events'];c.close()
  b.close()
 assert not errors,errors
finally:
 (E/'animals-report.json').write_text(json.dumps({'rows':rows,'audio':audio,'errors':errors},indent=2))
