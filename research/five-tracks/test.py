import pathlib,json,sys,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');kind=sys.argv[1];r={'track':kind,'errors':[],'rows':{}}
def look(p,x,z,yaw,pitch=.12):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','candidate'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
   p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=60000)
   p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   q=p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary()})')
   r['rows'][name]={'p':q['p'],'obstacles':q['h']['obstacles'],'coffins':q['h']['extra']['coffins'],'set':q['set']}
   h=next(a for a in q['set']['records'] if a['kind']=='horse');xx,zz=h['x'],h['z'];a=h['ang'];fx,fz=math.cos(a),-math.sin(a)
   look(p,xx+fx*2.6,zz+fz*2.6,math.atan2(-fx,-fz),.18);shot(p,name+'-front')
   if kind in ('horse','rider') and name=='candidate':
    samples=[]
    for i in range(40):
     p.evaluate('qa.step(4)');samples.append(p.evaluate('qa.paperMotionInfo()'))
     if i in (1,4,8,12):shot(p,'motion-'+str(i))
    r['motion']=samples;assert max(a['energy'] for a in samples)>.9 and len({str(a['vertices']) for a in samples})>15 and all(a['root']==samples[0]['root'] for a in samples)
    assert max(a['bursts'] for a in samples)>=1
    pcm=p.evaluate('qa.horsePCM()');r['pcm']={'samples':len(pcm),'peak':max(abs(x) for x in pcm),'rms':math.sqrt(sum(x*x for x in pcm)/len(pcm))};assert .03<r['pcm']['rms']<.5
    if kind=='rider':assert max(a['rider']['arm'] for a in samples)-min(a['rider']['arm'] for a in samples)>1.2
    p.locator('#pause').tap();before=p.evaluate('qa.paperMotionInfo()');p.evaluate('qa.step(20)');assert p.evaluate('qa.paperMotionInfo().clock')==before['clock'];p.locator('#resume').tap()
    look(p,0,0,0);p.evaluate('qa.step(35)');assert p.evaluate('qa.paperMotionInfo().energy')<.01
   if kind=='gaze' and name=='candidate':
    frames=[]
    for a in p.evaluate('qa.paperGaze()'):
     for offset in (-.65,.65,0):
      ang=a['ang']+offset;px=a['x']-2.1*math.sin(ang);pz=a['z']-2.1*math.cos(ang);look(p,px,pz,math.atan2(a['x']-px,a['z']-pz));p.evaluate('qa.step(25)');v=next(g for g in p.evaluate('qa.paperGaze()') if g['x']==a['x']);frames.append(v);assert abs(v['head'])<=.78 and abs(v['head']-offset)<.08;shot(p,'gaze-'+str(len(frames)))
    look(p,0,0,0);p.evaluate('qa.step(40)');assert all(abs(a['head'])<.01 for a in p.evaluate('qa.paperGaze()'));r['gaze']=frames
   if kind=='grave' and name=='candidate':
    g=p.evaluate('qa.graveDetails()');assert len(g['records'])==15 and g['ready'];r['grave']=g
    for a in [x for x in g['records'] if x['portrait']]:
     fx,fz=a['front'];look(p,a['x']+fx*1.55,a['z']+fz*1.55,math.atan2(-fx,-fz),.22);assert p.locator('#grave-talk').is_visible();p.locator('#grave-talk').tap();assert p.evaluate('qa.graveDetails().reply.id')==a['id'];shot(p,'grave-'+str(a['id']));look(p,0,0,0);assert not p.locator('#grave-talk').is_visible()
   look(p,0,0,0);p.evaluate("qa.key('w',true);qa.step(24);qa.key('w',false)")
   r['rows'][name]['motion']=p.evaluate('()=>{let p=qa.inspect();return [p.x,p.z,p.steps,p.yaw,p.pitch]}')
   c.close()
  b.close()
 a,d=r['rows']['baseline'],r['rows']['candidate'];assert a['motion']==d['motion'] and a['obstacles']==d['obstacles'] and a['coffins']==d['coffins']
 assert d['p']['triangles']<=172000 and not r['errors'];r['pass']=True
finally:
 (E/'report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
