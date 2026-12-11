import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');r={'errors':[],'rows':{},'gazes':[],'contacts':[],'graves':[]}
def look(p,x,z,yaw,pitch=.15):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def state(p):return p.evaluate('()=>{let p=qa.inspect();return [p.x,p.z,p.steps,p.yaw,p.pitch]}')
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','G'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html');p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=60000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   q=p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary(),g:qa.gait()})')
   h=next(a for a in q['set']['records'] if a['kind']=='horse');bed=next(a for a in q['h']['extra']['coffins'] if a['kind']=='ajar')
   row={'p':q['p'],'obstacles':q['h']['obstacles'],'coffins':q['h']['extra']['coffins'],'motion':[],'mounds':p.evaluate('qa.moundBudget()'),'records':q['set']['records']};r['rows'][name]=row
   for x,z,yaw in [(0,0,0),(h['x']-1.6,h['z'],math.pi/2),(bed['x'],bed['z']-2.0,0)]:
    look(p,x,z,yaw);p.evaluate("qa.key('w',true)")
    for i in range(8):p.evaluate('qa.step(3)');row['motion'].append(state(p))
    p.evaluate("qa.key('w',false)")
   if name=='baseline':c.close();continue
   assert q['p']['triangles']==171970 and q['p']['webgl']==2
   # Combined proximity, head/eye follow, paper horse and real whip contact.
   girl=p.evaluate('qa.paperGirlGaze()');boy=p.evaluate('qa.paperGaze()')
   for kind,a in [('girl',girl),('rider',h),*[(str(i),g) for i,g in enumerate(boy)]]:
    for off in (-.65,.65,0):
     t=a['ang']+off;fx,fz=(math.cos(t),-math.sin(t)) if kind=='rider' else (-math.sin(t),-math.cos(t));look(p,a['x']+2.6*fx,a['z']+2.6*fz,math.atan2(-fx,-fz));p.evaluate('qa.step(33)')
     expr='qa.paperGirlGaze()' if kind=='girl' else 'qa.paperMotionInfo().rider' if kind=='rider' else 'qa.paperGaze()['+kind+']'
     v=p.evaluate(expr);assert abs(v['head']-off)<.08 and abs(v['head'])<=.78;r['gazes'].append({'kind':kind,'target':off,'actual':v});shot(p,'combined-gaze-'+kind+'-'+str(len(r['gazes'])))
   t=h['ang']+1.1;fx,fz=math.cos(t),-math.sin(t);look(p,h['x']+3*fx,h['z']+3*fz,math.atan2(-fx,-fz))
   for i in range(104):
    p.evaluate('qa.step(1)');v=p.evaluate('qa.paperMotionInfo()');r['contacts'].append(v)
    if i%26==0:shot(p,'combined-whip-'+str(i))
   valid=[v for v in r['contacts'] if v['rider']['contactDistance'] is not None and math.dist(v['rider']['tip'],v['rider']['rump'])<.025];assert valid and len({tuple(v['root']) for v in r['contacts']})==1 and max(v['rider']['impact'] for v in r['contacts'])>.8
   pcm=p.evaluate('qa.horsePCM()');r['pcm']={'samples':len(pcm),'peak':max(abs(x) for x in pcm),'rms':math.sqrt(sum(x*x for x in pcm)/len(pcm))};assert .03<r['pcm']['rms']<.5 and r['contacts'][-1]['bursts']>=1
   g=p.evaluate('qa.graveDetails()');assert len(g['records'])==15 and g['ready']
   for a in [x for x in g['records'] if x['portrait']]:
    fx,fz=a['front'];look(p,a['x']+fx*1.55,a['z']+fz*1.55,math.atan2(-fx,-fz),.22);assert p.locator('#grave-talk').is_visible();p.locator('#grave-talk').tap();v=p.evaluate('qa.graveDetails().reply');assert v['id']==a['id'];r['graves'].append(v);shot(p,'combined-grave-'+str(a['id']));look(p,0,0,0);assert not p.locator('#grave-talk').is_visible()
   look(p,bed['x'],bed['z']-1.65,0,.22);assert p.locator('#coffin-rest').is_visible();before=state(p);p.locator('#coffin-rest').tap();assert p.evaluate('qa.coffinRest().resting') and not p.locator('#grave-talk').is_visible()
   p.evaluate("qa.key('w',true);qa.step(24);qa.key('w',false)");assert state(p)==before;shot(p,'combined-sleep');p.locator('#coffin-wake').tap();assert not p.evaluate('qa.coffinRest().resting') and state(p)==before;shot(p,'combined-wake')
   look(p,0,0,0);assert not p.locator('#coffin-rest').is_visible();p.locator('#pause').tap();before=p.evaluate('qa.paperMotionInfo()');p.evaluate('qa.step(20)');assert p.evaluate('qa.paperMotionInfo().clock')==before['clock'];p.locator('#restart').tap();assert p.evaluate('qa.coffinRest().count')==0 and p.evaluate('qa.graveDetails().reply') is None and p.evaluate('qa.paperMotionInfo().rider.contactCount')==0
   r['reset']=p.evaluate('qa.inspect()');assert r['reset']['triangles']==171970;shot(p,'combined-reset');c.close()
  b.close()
 a,d=r['rows']['baseline'],r['rows']['G'];assert a['motion']==d['motion'] and a['obstacles']==d['obstacles'] and a['coffins']==d['coffins'] and a['mounds']==d['mounds'];assert not r['errors'];r['pass']=True
finally:(E/'report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
