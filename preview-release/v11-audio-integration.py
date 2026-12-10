import json,math,pathlib,struct,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('preview-evidence');root=pathlib.Path('/tmp/zhiguai-fixed/zhiguai')
(root/'visual-baseline.html').write_bytes(pathlib.Path('_visual-baseline.html').read_bytes())
base='http://127.0.0.1:8769/zhiguai/';rows=[];errors=[];samples={};states={}
def check(name,v):
 rows.append({'name':name,'pass':bool(v)});assert v,name
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label,url in [('A','visual-baseline.html'),('B','preview/night-road/')]:
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script("window.__audioContexts=[];const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...a){super(...a);window.__audioContexts.push(this)}};")
   page.goto(base+url,wait_until='load');page.wait_for_function('!!window.qa')
   page.locator('#start').tap();page.evaluate('qa.start()')
   page.wait_for_function("__audioContexts.length>0 && __audioContexts.every(a=>a.state==='running')")
   samples[label]=page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))")
   initial=page.evaluate('qa.inspect()');check(label+' WebGL and geometry',initial['webgl']==2 and initial['triangles']==133374)
   page.evaluate("qa.key('w',true);qa.step(5)")
   g=page.evaluate('qa.gait()');page.locator('#perspective').tap();check(label+' view switch in air',page.evaluate('qa.gait()')==g and page.evaluate('qa.perspective().mode')=='third')
   page.evaluate("qa.key('w',false);qa.step(12)")
   page.locator('#perspective').tap();page.locator('#pause').tap();page.locator('#restart').tap()
   page.wait_for_function("__audioContexts.every(a=>a.state==='running')")
   page.evaluate("qa.key('w',true);qa.step(240);qa.key('w',false)")
   events=page.evaluate('qa.ambience().events')
   check(label+' runtime crow and bat',len(events)==3 and all(e['audio'] for e in events) and {e['kind'] for e in events}=={'crow','bat'})
   states[label]={'events':events,'gait':page.evaluate('qa.gait()'),'visitor':page.evaluate('qa.visitors()'),'camera':page.evaluate('qa.perspective()')}
   if label=='B':
    check('visible attribution',page.get_by_text('Crow recording: Zeimusu',exact=False).count()==1)
    page.screenshot(path=str(E/'audio-integration-runtime.png'))
   c.close()
  b.close()
 raw=(E/'crow-candidate.s16').read_bytes();expected=[n/32768 for (n,) in struct.iter_unpack('<h',raw)]
 check('accepted real PCM exact equality',samples['B'][0]==expected and len(expected)==72000)
 check('crow replaced',samples['A'][0]!=samples['B'][0] and len(samples['A'][0])==34800)
 check('bat unchanged',samples['A'][1]==samples['B'][1] and len(samples['B'][1])==17280)
 rms=math.sqrt(sum(x*x for x in expected)/len(expected));check('finite unclipped audible',.005<rms<.9 and all(math.isfinite(x) and abs(x)<1 for x in expected))
 check('runtime event timing and visual state unchanged',states['A']==states['B'])
 check('no page errors',not errors)
finally:
 (E/'audio-integration.json').write_text(json.dumps({'rows':rows,'errors':errors,'states':states,'pcm_lengths':{k:[len(x) for x in v] for k,v in samples.items()}},indent=2))
