import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');r={'errors':[],'states':[],'motion':{},'original':{}}
def state(p):return p.evaluate('qa.nightScore()')
def look(p,x,z,yaw=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,.12])
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','G'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
   p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=60000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   if name=='G':p.wait_for_function('qa.nightScore().ready',timeout=30000)
   r['original'][name]=p.evaluate('()=>({triangles:qa.inspect().triangles,obstacles:qa.mortuary().obstacles,coffins:qa.mortuary().extra.coffins,mounds:qa.moundBudget(),paper:qa.paperSet(),pcm:qa.horsePCM()})')
   p.evaluate("qa.camera(0,0,0,0);qa.key('w',true)");samples=[]
   for i in range(8):
    p.evaluate('qa.step(3)');samples.append(p.evaluate('()=>{let p=qa.inspect();return [p.x,p.z,p.steps,p.yaw,p.pitch]}'))
   p.evaluate("qa.key('w',false)");r['motion'][name]=samples
   if name=='baseline':c.close();continue
   r['initial_before_wait']=state(p);p.wait_for_function("qa.nightScore().context==='running'",timeout=10000);v=state(p);r['states'].append(v);assert v['zone']=='road' and v['starts']==1 and abs(v['duration']-36)<=1/24000 and v['context']=='running',v
   h=p.evaluate("qa.paperSet().records.find(q=>q.kind==='horse')");look(p,h['x']-2,h['z']);p.evaluate('qa.step(15)');v=state(p);assert v['zone']=='paper' and v['target']==.42;r['states'].append(v)
   h=p.evaluate('qa.mortuary()');look(p,h['center'][0],108.5);v=state(p);assert v['zone']=='hall' and v['target']==.62;r['states'].append(v)
   bed=next(x for x in h['extra']['coffins'] if x['kind']=='ajar');look(p,bed['x'],bed['z']-1.65);assert p.locator('#coffin-rest').is_visible();p.locator('#coffin-rest').tap();v=state(p);assert v['zone']=='rest' and v['target']==.35;r['states'].append(v);p.locator('#coffin-wake').tap();assert state(p)['zone']!='rest'
   p.locator('#pause').tap();p.wait_for_function("qa.nightScore().context==='suspended'");p.locator('#music-level').tap();assert state(p)['level']==.5;p.locator('#music-level').tap();assert state(p)['target']==0
   p.locator('#sound').tap();assert state(p)['master']==0;p.locator('#sound').tap();p.locator('#music-level').tap();assert state(p)['level']==1
   p.locator('#resume').tap();p.wait_for_function("qa.nightScore().context==='running'");assert state(p)['starts']==1
   p.locator('#pause').tap();p.locator('#restart').tap();r['restart_immediate']=state(p);assert r['restart_immediate']['zone']=='road' and r['restart_immediate']['starts']==1 and r['restart_immediate']['target']==.9,r['restart_immediate'];p.wait_for_function("qa.nightScore().context==='running'");r['restart_running']=state(p);assert r['restart_running']['starts']==1
   p.screenshot(path=str(E/'sound-menu-game.png'));c.close()
  b.close()
 a,d=r['original']['baseline'],r['original']['G'];assert a==d and a['triangles']==171970 and r['motion']['baseline']==r['motion']['G'] and not r['errors'];r['pass']=True
finally:
 # Compare complete horse PCM before compacting the report.
 for a in r['original'].values():
  if 'pcm' in a:
   import hashlib,struct
   v=a.pop('pcm');a['horse_pcm_sha']=hashlib.sha256(struct.pack('<%df'%len(v),*v)).hexdigest()
 (E/'game-audio-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
