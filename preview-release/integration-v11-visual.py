import json,math,pathlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('preview-evidence'); root=pathlib.Path('/tmp/zhiguai-fixed/zhiguai');(root/'baseline-v10.html').write_bytes(pathlib.Path('_baseline-v10.html').read_bytes())
base='http://127.0.0.1:8769/zhiguai/';rows=[];errors=[];audio=[];integration=[]
def check(name,value):
 rows.append({'name':name,'pass':bool(value)})
 assert value,name
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
  page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base,wait_until='load');page.evaluate('navigator.serviceWorker.ready.then(r=>r.scope)');page.wait_for_function('!!navigator.serviceWorker.controller')
  baseline=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  reference=baseline.new_page();reference.on('pageerror',lambda e:errors.append(str(e)))
  reference.goto(base+'baseline-v10.html',wait_until='load');reference.wait_for_function('!!window.qa')
  pcm=reference.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))")
  baseline.close()
  page.add_init_script("window.__audioContexts=[];const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...a){super(...a);window.__audioContexts.push(this)}};")
  page.goto(base+'preview/night-road/',wait_until='load');page.wait_for_function('!!window.qa && !!qa.gait')
  check('version','V0.11' in page.locator('#intro').inner_text())
  page.locator('#start').tap();page.evaluate('qa.start()');page.wait_for_function("__audioContexts.length>0 && __audioContexts.every(a=>a.state==='running')");page.evaluate('qa.render()')
  start=page.evaluate('qa.inspect()');check('WebGL2',start['webgl']==2);check('geometry',start['triangles']==133374)
  check('PCM exact baseline equality',pcm==page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"))
  for k,v in zip(['crow','bat'],pcm):
   rms=math.sqrt(sum(x*x for x in v)/len(v));check(k+' PCM audible and finite',.005<rms<.9 and max(map(abs,v))<=1);audio.append({'kind':k,'samples':len(v),'rms':rms})
  page.evaluate("qa.key('w',true);qa.step(5)")
  a=page.evaluate('({g:qa.gait(),p:qa.inspect(),v:qa.perspective()})')
  check('real air',.10<a['g']['lift']<=.160001 and a['p']['z']>0)
  page.locator('#perspective').tap()
  z=page.evaluate('({g:qa.gait(),p:qa.inspect(),v:qa.perspective()})')
  check('third avatar',z['v']['mode']=='third' and z['v']['avatar']);check('gait continuity',z['g']==a['g'])
  page.evaluate("qa.key('w',false);qa.step(12)")
  stop=page.evaluate('({g:qa.gait(),p:qa.inspect()})')
  check('landed',stop['g']['lift']==0 and stop['g']['landings']==1);check('no release drift',stop['p']['z']==z['p']['z'])
  page.locator('#perspective').tap();check('first view',page.evaluate("qa.perspective().mode==='first'"))
  page.locator('#pause').tap();page.locator('#restart').tap();check('restart reset',page.evaluate('qa.gait().landings')==0)
  page.wait_for_function("__audioContexts.every(a=>a.state==='running')")
  audio.append({'after_restart':page.evaluate('__audioContexts.map(a=>({state:a.state,time:a.currentTime}))')})
  page.evaluate("qa.key('w',true);qa.step(120);qa.key('w',false)")
  end=page.evaluate('qa.inspect()');check('distance',abs(end['z']-21.6)<.648);check('cadence',end['steps']==15)
  page.evaluate("qa.key('w',true);qa.step(120);qa.key('w',false)")
  events=page.evaluate('qa.ambience().events');audio.append({'events':events})
  for k in ['crow','bat']:check(k+' runtime audio event',any(e['kind']==k and e['audio'] for e in events))
  page.screenshot(path=str(E/'runtime-regression.png'))
  # Reuse accepted state records, not independent A/B re-runs.
  scene_rows=json.loads(next(pathlib.Path('_visitor_evidence').rglob('comparison.json')).read_text())['rows']
  art_rows=json.loads(next(pathlib.Path('_art_evidence').rglob('comparison.json')).read_text())['rows']
  check('accepted visitor and art reports',len([r for r in scene_rows if 'p' in r])==28 and len([r for r in art_rows if 'p' in r])==12)
  for view in ['first','third']:
   page.locator('#pause').tap();page.locator('#restart').tap()
   if page.evaluate('qa.perspective().mode')!=view:page.locator('#perspective').tap()
   check(view+' restart visitor state',page.evaluate("()=>{let v=qa.visitors();return !v.extinguished&&!v.nearShrine&&!v.seen&&!v.vanished&&v.fade===0}"))
   page.wait_for_function("__audioContexts.every(a=>a.state==='running')")
   for zz in [0,12,21,40,49,65,70]:
    page.evaluate("z=>{qa.camera(6*Math.sin(z*.041)+3*Math.sin(z*.083),z,0,0);qa.step(30)}",zz)
    d=page.evaluate("()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),event:qa.visitors()})")
    q=next(q for q in scene_rows if q['label']=='B' and q['view']==view and q['z']==zz)
    a=next((q for q in art_rows if q.get('label')=='B' and q.get('view')==view and q.get('z')==zz),None)
    integration.append({'view':view,'z':zz,**d})
    check(f'{view} {zz} visitor equivalence',d['event']==q['event'])
    check(f'{view} {zz} geometry and WebGL',d['p']['triangles']==133374 and d['p']['webgl']==2)
    if a is not None:check(f'{view} {zz} camera equivalence',all(abs(x-y)<1e-6 for x,y in zip(d['v']['camera'],a['v']['camera'])) and abs(d['v']['distance']-a['v']['distance'])<1e-6 and d['v']['avatar']==a['v']['avatar'])
    if zz in [12,21,40,49,70]:page.screenshot(path=str(E/f'integration-{view}-{zz}.png'))
  page.goto(base+'preview/',wait_until='load');check('preview routes',page.locator('#moon-preview').count()==1 and page.locator('#paper-preview').count()==1)
  page.goto(base,wait_until='load');check('stable isolation',page.locator('#moon-preview').count()==0)
  check('no page errors',not errors);b.close()
finally:
 (E/'runtime-regression.json').write_text(json.dumps({'rows':rows,'audio':audio,'errors':errors,'integration':integration},indent=2))
