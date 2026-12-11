import pathlib,json,math,sys
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');kind=sys.argv[1];r={'errors':[],'frames':[],'rows':{}}
def look(p,x,z,yaw,pitch=.15):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','candidate'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html');p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=60000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   q=p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary()})');r['rows'][name]={'p':q['p'],'obstacles':q['h']['obstacles'],'coffins':q['h']['extra']['coffins']}
   subject=next(a for a in q['set']['records'] if a['kind']==('girl' if kind=='girl' else 'horse'));a=subject['ang'];xx,zz=subject['x'],subject['z']
   for i,off in enumerate((-.65,.65,0)):
    t=a+off;fx,fz=(-math.sin(t),-math.cos(t)) if kind=='girl' else (math.cos(t),-math.sin(t));look(p,xx+2.6*fx,zz+2.6*fz,math.atan2(-fx,-fz));p.evaluate('qa.step(3)')
    if name=='candidate':
     expr='qa.paperGirlGaze()' if kind=='girl' else 'qa.paperMotionInfo().rider';early=p.evaluate(expr)
    p.evaluate('qa.step(30)')
    if name=='candidate':
     v=p.evaluate(expr);r['frames'].append({'target':off,'early':early,'settled':v});assert abs(v['head']-off)<.025 and abs(v['head'])<=.78
     if kind=='girl':assert v['eyeCount']==2
    shot(p,name+'-gaze-'+str(i))
   if kind=='rider' and name=='candidate':
    fx,fz=math.cos(a+1.1),-math.sin(a+1.1);look(p,xx+3*fx,zz+3*fz,math.atan2(-fx,-fz));samples=[]
    for i in range(104):
     p.evaluate('qa.step(1)');v=p.evaluate('qa.paperMotionInfo()');samples.append(v)
     if i%13==0 or (v['rider']['contactDistance'] is not None and v['rider']['contactDistance']<.025 and len([x for x in samples if x['rider']['contactDistance'] is not None and x['rider']['contactDistance']<.025])<=2):shot(p,'side-'+str(i))
    r['contact']=samples;valid=[v for v in samples if v['rider']['contactDistance'] is not None and v['rider']['contactDistance']<.025];assert valid and max(v['rider']['contactCount'] for v in samples)>=1 and max(v['rider']['impact'] for v in samples)>.8
    for v in valid:
     z=v['rider'];assert math.dist(z['tip'],z['rump'])<.025
    assert len({tuple(v['root']) for v in samples})==1
   if name=='candidate':
    look(p,0,0,0);p.evaluate('qa.step(50)');v=p.evaluate('qa.paperGirlGaze()' if kind=='girl' else 'qa.paperMotionInfo().rider');assert abs(v['head'])<.01;r['far']=v
   look(p,0,0,0);p.evaluate("qa.key('w',true);qa.step(24);qa.key('w',false)");r['rows'][name]['motion']=p.evaluate('()=>{let p=qa.inspect();return [p.x,p.z,p.steps,p.yaw,p.pitch]}');c.close()
  b.close()
 a,d=r['rows']['baseline'],r['rows']['candidate'];assert a['p']['triangles']==d['p']['triangles']<=172000 and a['motion']==d['motion'] and a['obstacles']==d['obstacles'] and a['coffins']==d['coffins'] and not r['errors'];r['pass']=True
finally:(E/'report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
