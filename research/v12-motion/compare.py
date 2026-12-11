import json, pathlib, math, time, hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);rows=[];errors=[];audio={};frames={}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ['A','E']:
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   t=time.monotonic();page.goto('http://127.0.0.1:8769/'+label+'.html',wait_until='load');page.wait_for_function('!!window.qa')
   if label=='E':
    page.wait_for_function('qa.perspective().l2.textureLoaded || qa.perspective().l2.textureError',timeout=20000)
    tinfo=page.evaluate('qa.perspective().l2');assert tinfo['textureLoaded'] and tinfo['textureError'] is None and tinfo['textureSize']=={'width':2048,'height':1024},tinfo
   load=time.monotonic()-t
   page.locator('#start').tap();page.evaluate('qa.start()');page.evaluate('qa.render()')
   audio[label]=page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))")
   assert page.evaluate('qa.inspect().webgl')==2
   if label=='E':assert page.evaluate("!qa.perspective().l2.visible && qa.perspective().l2.rigEnabled")
   page.screenshot(path=str(E/f'{label}-first.png'))
   page.locator('#perspective').tap()
   for z,yaw in [(0,0),(12,0),(40,0),(40,math.pi/4),(40,math.pi)]:
    page.evaluate("([z,yaw])=>{qa.camera(6*Math.sin(z*.041)+3*Math.sin(z*.083),z,yaw,0);qa.render()}",[z,yaw])
    d=page.evaluate("()=>({p:qa.inspect(),v:qa.perspective(),g:qa.gait(),event:qa.visitors()})")
    if label=='E':
     l=d['v']['l2'];assert l['triangles']==16000 and l['vertices']==9649 and l['ready'] and l['textureLoaded'] and l['textureError'] is None and l['textureSize']=={'width':2048,'height':1024}
     assert l['visible']==d['v']['avatar'] and l['rigEnabled']==(not d['v']['avatar'])
     assert l['materialDirectIntensity']==1.6 and l['fill']==[.18,.18,.18] and l['sharedFill']
     if l['visible']:assert abs(l['worldMin'][1]-d['v']['root'][1])<.001
    rows.append({'label':label,'z':z,'yaw':yaw,'load_s':load,**d})
    page.screenshot(path=str(E/f'{label}-third-{z}-{yaw:.2f}.png'))
   page.locator('#perspective').tap();page.evaluate('qa.render()')
   assert page.evaluate("qa.perspective().mode==='first'")
   if label=='E':assert page.evaluate("!qa.perspective().l2.visible && qa.perspective().l2.rigEnabled")
   frames[label]=page.evaluate("()=>{let t=performance.now();for(let i=0;i<30;i++)qa.render();return (performance.now()-t)/30}")
   c.close()
  b.close()
 assert not errors and audio['A']==audio['E']
 a=[r for r in rows if r['label']=='A'];d=[r for r in rows if r['label']=='E']
 assert len(a)==len(d)==5
 for x,y in zip(a,d):
  assert x['v']['camera']==y['v']['camera'] and x['v']['rotation']==y['v']['rotation'] and x['g']==y['g'] and x['event']==y['event']
 assert any(r['v']['l2']['visible'] for r in d)
finally:
 (E/'comparison.json').write_text(json.dumps({'rows':rows,'errors':errors,'audio_lengths':{k:list(map(len,v)) for k,v in audio.items()},'audio_sha256':{k:hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest() for k,v in audio.items()},'software_render_cpu_ms':frames,'scope':'bounded texture fill; compare frozen B and C artifacts 16478118026/16478786714; visual and animation gate pending'},indent=2))
