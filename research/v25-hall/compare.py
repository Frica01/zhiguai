import pathlib,json,math,hashlib,wave,struct
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];flight=[];walk=[];errors=[];pcmstats={};base=json.loads(pathlib.Path('_base/register-report.json').read_text())
assert len(base['rows'])==6 and not base['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),f:qa.festival(),hall:qa.mortuary(),story:qa.roadStory(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def safe(d):
 x,z=d['p']['x'],d['p']['z'];assert all(not(abs(x-b['x'])<b['w']/2+.27-1e-8 and abs(z-b['z'])<b['d']/2+.27-1e-8) for b in d['hall']['obstacles'])
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8769/D.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
  p.wait_for_function('qa.mortuary().extra.scare.audioReady')
  d=read(p);h=d['hall'];extra=h['extra'];hx,hy,hz=h['center'];assert extra['width']==11.3 and extra['depth']==6.4 and len(extra['coffins'])==3
  assert [q['kind'] for q in extra['coffins']]==['plot','red-line','ajar'];bound,op=extra['coffins'][1:]
  assert bound['cords']==17 and op['opening']>.35 and op['shift']==.43
  assert d['p']['meshes']<=440 and d['p']['triangles']<=170000
  assert h['coffin']==base['rows'][0]['hall']['coffin'] and h['tablet']==base['rows'][0]['hall']['tablet'] and h['register']==base['rows'][0]['hall']['register']
  assert h['seal']==base['rows'][0]['hall']['seal']
  assert not extra['scare']['active'] and not extra['scare']['events']
  pcm=p.evaluate('qa.hallPCM()');peak=max(map(abs,pcm));rms=math.sqrt(sum(x*x for x in pcm)/len(pcm));assert len(pcm)==18720 and .05<peak<.86 and .005<rms<.3
  pcmstats={'samples':len(pcm),'rate':24000,'peak':peak,'rms':rms}
  with wave.open(str(E/'coffin-bat.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(struct.pack('<'+'h'*len(pcm),*[round(x*32767) for x in pcm]))
  old=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert old==base['audio_sha256']
  cam(p,hx,103.8,0,-.04);shot(p,'hall-wide');rows.append(read(p))
  cam(p,bound['x']+.95,106.6,-.34,.30);shot(p,'red-line-coffin');rows.append(read(p))
  cam(p,op['x']-.95,106.25,.15,.28);shot(p,'ajar-coffin-before');rows.append(read(p));assert not read(p)['hall']['extra']['scare']['events']
  p.keyboard.down('w')
  for i in range(30):
   step(p,1);d=read(p);safe(d);walk.append(d)
   if d['hall']['extra']['scare']['events']:break
  p.keyboard.up('w')
  d=read(p);sc=d['hall']['extra']['scare'];assert len(sc['events'])==1 and sc['events'][0]['audio'] and sc['active']
  shot(p,'bat-emergence');flight.append(sc)
  for i in range(35):
   step(p,1);sc=read(p)['hall']['extra']['scare'];flight.append(sc)
   if i in (4,10,18):shot(p,f'bat-flight-{i}')
   assert len(sc['events'])==1
  assert flight[5]['position'][1]>flight[0]['position'][1] and flight[20]['position'][2]<flight[0]['position'][2]
  assert len({tuple(q['wings']) for q in flight if q['active']})>10
  step(p,8);assert not read(p)['hall']['extra']['scare']['active']
  cam(p,hx,104);step(p,10);cam(p,op['x']-.95,op['z']-1.25);step(p,10);assert len(read(p)['hall']['extra']['scare']['events'])==1
  # Original clue sequence still usable without moving its props or causing another scare.
  ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
  cam(p,ax,az-1.25,0,.1);p.locator('#hall-inspect').tap();assert read(p)['hall']['observed']
  cam(p,sx,sz,0,.55);p.locator('#hall-inspect').tap();assert read(p)['hall']['linked']
  cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap();assert read(p)['hall']['registerRead'];shot(p,'register-retained')
  p.locator('#pause').tap();before=read(p);step(p,20);after=read(p);assert before['p']==after['p'] and before['hall']['extra']['scare']['events']==after['hall']['extra']['scare']['events']
  p.locator('#restart').tap();d=read(p);assert not d['hall']['extra']['scare']['events'] and not d['hall']['extra']['scare']['active'] and not d['hall']['registerRead'] and d['p']['z']==0
  assert not errors,errors
  c.close();browser.close()
finally:
 (E/'hall-report.json').write_text(json.dumps({'rows':rows,'walk':walk,'flight':flight,'pcm':pcmstats,'errors':errors},indent=2))
