import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');r={'errors':[],'original':{},'samples':[]}
import base64,struct,hashlib
def frame(p,name):
 data=p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}")
 assert data.startswith('data:image/png;base64,')
 raw=base64.b64decode(data.split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 width,height=struct.unpack('>II',raw[16:24]);assert width>0 and height>0
 (E/(name+'.png')).write_bytes(raw)
 return {'sha256':hashlib.sha256(raw).hexdigest(),'width':width,'height':height,'bytes':len(raw),'source':'rendered WebGL canvas'}
def look(p,x,z,yaw=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,.12])
def state(p):return p.evaluate('qa.suona()')
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','G'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
   p.wait_for_function('window.qa?.loading().ready',timeout=90000);p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=60000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running'",timeout=30000)
   original=p.evaluate('()=>({triangles:qa.inspect().triangles,obstacles:qa.mortuary().obstacles,coffins:qa.mortuary().extra.coffins,cords:qa.mortuary().extra.cordSurface,seal:qa.mortuary().seal,mounds:qa.moundBudget(),pcm:qa.horsePCM(),paper:qa.paperSet(),score:qa.nightScore().duration})')
   import hashlib,struct
   pcm=original.pop('pcm');original['pcm_sha']=hashlib.sha256(struct.pack('<%df'%len(pcm),*pcm)).hexdigest();r['original'][name]=original
   p.evaluate("qa.camera(0,0,0,0);qa.key('w',true)");moves=[]
   for i in range(8):p.evaluate('qa.step(3)');moves.append(p.evaluate('()=>{let p=qa.inspect();return [p.x,p.z,p.steps,p.yaw,p.pitch]}'))
   p.evaluate("qa.key('w',false)");original['motion']=moves
   if name=='baseline':c.close();continue
   p.wait_for_function('qa.suona().ready');assert abs(state(p)['duration']-6)<=1/24000
   h=p.evaluate("qa.paperSet().records.find(q=>q.kind==='horse')");a=h['ang']+.55
   look(p,h['x']+2.6*math.cos(a),h['z']-2.6*math.sin(a),math.atan2(-math.cos(a),math.sin(a)))
   for i in range(110):
    p.evaluate('qa.step(1)')
    v=p.evaluate('()=>({cue:qa.suona(),horse:qa.paperMotionInfo(),score:qa.nightScore()})');r['samples'].append({'cue':v['cue'],'energy':v['horse']['energy'],'contact':v['horse']['rider']['contactCount'],'head':v['horse']['rider']['head'],'root':v['horse']['root'],'score':v['score']})
    if v['cue']['starts']:break
   v=r['samples'][-1];assert v['cue']['playing'] and v['cue']['starts']==1 and v['cue']['last']['contact']==v['contact'] and v['energy']>.52 and abs(v['head'])>.1 and v['cue']['duck']==.55,v
   r['contactFrame']=frame(p,'suona-contact')
   p.evaluate('qa.step(100)');assert state(p)['starts']==1
   look(p,0,0);assert not state(p)['playing'] and state(p)['duck']==1
   p.locator('#pause').tap();p.wait_for_function("qa.nightScore().context==='suspended'");assert not state(p)['playing'];p.locator('#resume').tap();p.wait_for_function("qa.nightScore().context==='running'")
   p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#restart').tap();r['restart']=state(p);assert r['restart']['starts']==0
   assert p.evaluate('qa.nightScore().starts')==1
   c.close()
  b.close()
 a,g=r['original']['baseline'],r['original']['G'];assert a['triangles']==171490 and g['triangles']==171970 and {k:v for k,v in a.items() if k!='triangles'}=={k:v for k,v in g.items() if k!='triangles'} and not r['errors'];r['pass']=True
finally:(E/'suona-game-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
