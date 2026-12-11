import json, pathlib, math, hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence'); rows={};errors=[];audio={};timings={}
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('M','S'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('http://127.0.0.1:8769/'+label+'.html',wait_until='load')
   page.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   assert page.evaluate('qa.inspect().webgl')==2
   page.locator('#start').tap();page.evaluate('qa.start()')
   page.evaluate('qa.camera(0,0,0,0)')
   page.screenshot(path=str(E/f'{label}-first.png'))
   audio[label]=hashlib.sha256(json.dumps(page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
   page.locator('#perspective').tap()
   rows[label]=[]
   page.keyboard.down('w')
   for k in range(72):
    if k==48:page.keyboard.up('w')
    page.evaluate('qa.step(1)')
    d=page.evaluate('()=>({p:qa.inspect(),v:qa.perspective(),g:qa.gait(),event:qa.visitors()})')
    rows[label].append(d)
    if label=='S':
     l=d['v']['l2'];m=l['motion']
     assert l['vertices']==9649 and l['triangles']==16000 and l['textureLoaded'] and l['textureError'] is None and l['textureSize']=={'width':2048,'height':1024}
     assert m['anchors']<1e-6 and 0<=m['amp']<=1 and m['max']<=.027
     sl=l['sleeve'];assert 0<=sl['amp']<=.012 and sl['max']<=.012001 and sl['offAxis']<1e-6
     if d['v']['avatar']:assert abs(l['worldMin'][1]-d['v']['root'][1])<.001
    if k in (0,2,4,6,9,12,19,35,47,55,71):page.screenshot(path=str(E/f'{label}-motion-{k:02}.png'))
   assert rows[label][-1]['g']['contact'] and rows[label][-1]['g']['landings']>=3
   assert max(d['g']['lift'] for d in rows[label])>.13
   assert all(d['v']['avatar'] for d in rows[label] if d['g']['active']) or any(d['v']['avatar'] and d['g']['active'] for d in rows[label])
   if label=='S':
    assert max(d['v']['l2']['motion']['max'] for d in rows[label])>.012
    assert rows[label][-1]['v']['l2']['motion']['max']<1e-6
    assert max(d['v']['l2']['sleeve']['max'] for d in rows[label])>.008
    assert rows[label][-1]['v']['l2']['sleeve']['max']<1e-6
   page.locator('#perspective').tap()
   assert page.evaluate("qa.perspective().mode==='first' && !qa.perspective().l2.visible && qa.perspective().l2.rigEnabled")
   page.screenshot(path=str(E/f'{label}-first-restored.png'))
   timings[label]=page.evaluate("()=>{const t=performance.now();for(let i=0;i<30;i++)qa.render();return (performance.now()-t)/30}")
   c.close()
  browser.close()
 assert not errors and audio['M']==audio['S']
 for x,y in zip(rows['M'],rows['S']):
  assert x['g']==y['g'] and x['event']==y['event']
  assert x['v']['l2']['motion']==y['v']['l2']['motion']
  for k in ('camera','rotation','root','distance','obstructed','avatar'):assert x['v'][k]==y['v'][k],k
  for k in ('x','z','steps','triangles','meshes'):assert x['p'][k]==y['p'][k],k
  assert abs((x['p']['elapsed']-rows['M'][0]['p']['elapsed'])-(y['p']['elapsed']-rows['S'][0]['p']['elapsed']))<1e-9,'relative elapsed'
finally:
 (E/'sleeve-comparison.json').write_text(json.dumps({'rows':rows,'errors':errors,'audio_sha256':audio,'software_render_cpu_ms':timings,'scope':'keyboard natural gait, lower garment preserved and sleeve field; independent braid/phone GPU unverified'},indent=2))
