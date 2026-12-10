import json,math,pathlib,wave,array,os
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);kind=os.environ['EXPERIMENT'];rows=[];errors=[];pcm={}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ['A','B']:
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script("window.__audioContexts=[];const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...a){super(...a);window.__audioContexts.push(this)}};")
   page.goto('http://127.0.0.1:8769/'+label+'.html',wait_until='load');page.wait_for_function('!!window.qa')
   page.locator('#start').tap();page.evaluate('qa.start()');page.wait_for_function("__audioContexts.length>0 && __audioContexts.every(a=>a.state==='running')")
   pcm[label]=page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))")
   if kind=='crow':
    v=pcm[label][0];a=array.array('h',(int(max(-1,min(1,x))*32767) for x in v))
    with wave.open(str(E/(label+'-crow.wav')),'wb') as w:w.setparams((1,2,24000,len(a),'NONE','not compressed'));w.writeframes(a.tobytes())
   for view in ['first','third']:
    if view=='third':page.locator('#perspective').tap()
    for zz in ([0,12,21,40,49,65,70] if kind=='shrine' else [0,12,40]):
     page.evaluate("z=>{qa.camera(6*Math.sin(z*.041)+3*Math.sin(z*.083),z,0,0);qa.step(30)}",zz)
     d=page.evaluate("()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),event:qa.visitors()})")
     rows.append({'label':label,'view':view,'z':zz,**d})
     if kind!='crow':page.screenshot(path=str(E/f'{label}-{view}-{zz}.png'))
    page.locator('#pause').tap();page.locator('#restart').tap()
    page.wait_for_function("__audioContexts.every(a=>a.state==='running')")
   if page.evaluate("qa.perspective().mode")=='third':page.locator('#perspective').tap()
   page.evaluate("qa.key('w',true);qa.step(5)")
   a=page.evaluate("()=>({g:qa.gait(),p:qa.inspect()})")
   assert .10<a['g']['lift']<=.160001 and a['p']['z']>0
   page.locator('#perspective').tap();assert page.evaluate("qa.gait()")==a['g']
   page.evaluate("qa.key('w',false);qa.step(12)");assert page.evaluate("qa.gait().landings")==1
   page.locator('#perspective').tap()
   page.locator('#pause').tap();page.locator('#restart').tap();page.wait_for_function("__audioContexts.every(a=>a.state==='running')")
   page.evaluate("qa.key('w',true);qa.step(240);qa.key('w',false)")
   events=page.evaluate('qa.ambience().events');assert all(any(e['kind']==k and e['audio'] for e in events) for k in ['crow','bat'])
   rows.append({'label':label,'runtime_audio':events})
   c.close()
  b.close()
 assert not errors,errors
 a=[r for r in rows if r['label']=='A' and 'p' in r];d=[r for r in rows if r['label']=='B' and 'p' in r]
 assert all(r['p']['webgl']==2 and r['g']['peak']==.16 for r in a+d)
 assert all(0<=r['p']['triangles']-q['p']['triangles']<=4500 for q,r in zip(a,d))
 if kind=='shrine':
  for view in ['first','third']:
   v=[r['event'] for r in d if r['view']==view]
   assert not v[0]['extinguished'] and any(x['extinguished'] for x in v) and any(x['nearShrine'] for x in v) and any(x['enabled'] for x in v) and v[-1]['vanished'] and v[-1]['fade']==0
  assert all(r['v']['camera']==q['v']['camera'] for q,r in zip(a,d))
 elif kind=='recast':
  assert all(r['event']==q['event'] for q,r in zip(a,d))
  assert all(r['v']['camera']==q['v']['camera'] for q,r in zip(a,d) if r['view']=='first')
  assert any(3.59<=r['v']['distance']<=3.61 for r in d if r['view']=='third')
 else:
  assert pcm['A'][0]!=pcm['B'][0] and len(pcm['B'][0])==72000
  assert all(math.isfinite(x) and abs(x)<=1 for x in pcm['B'][0])
  assert .005<math.sqrt(sum(x*x for x in pcm['B'][0])/72000)<.9
  assert all(r['event']==q['event'] and r['v']['camera']==q['v']['camera'] for q,r in zip(a,d))
 assert pcm['A'][1]==pcm['B'][1]
 if kind!='crow':assert pcm['A'][0]==pcm['B'][0]
finally:
 (E/'comparison.json').write_text(json.dumps({'rows':rows,'errors':errors,'pcm_lengths':{k:[len(x) for x in v] for k,v in pcm.items()}},indent=2))
