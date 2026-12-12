import json,pathlib,shutil
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');shutil.copy('research/night-suona/spatial.js',E/'spatial.js')
(E/'index.html').write_text('<!doctype html><meta charset=utf-8><button id=start>start</button><script src=spatial.js></script><script>start.onclick=()=>{window.ctx=new AudioContext();window.master=ctx.createGain();master.gain.value=.18;master.connect(ctx.destination);window.q=new SpatialSuona(ctx,master);ctx.resume()}</script>')
r={'errors':[]}
try:
 with sync_playwright() as w:
  b=w.chromium.launch();p=b.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/index.html')
  r['render']=p.evaluate("""async()=>{let rows=[];for(const [name,x,z,yaw] of [['near',0,0,0],['far',-14,0,0],['reverse',0,0,Math.PI]]){const c=new OfflineAudioContext(2,24000*6,24000),g=c.createGain();g.gain.value=.18;g.connect(c.destination);const q=new SpatialSuona(c,g);await q.prepare(await(await fetch('suona-bright.wav')).arrayBuffer());const space=SpatialSuona.space(x,z,yaw,5,3);q.start(space);const b=await c.startRendering();const rms=d=>Math.sqrt(d.reduce((a,v)=>a+v*v,0)/d.length);rows.push({name,space,left:rms(b.getChannelData(0)),right:rms(b.getChannelData(1)),peak:Math.max(...[0,1].map(k=>b.getChannelData(k).reduce((a,v)=>Math.max(a,Math.abs(v)),0)))})}return rows}""")
  a={x['name']:x for x in r['render']};assert a['near']['right']>a['near']['left'] and a['reverse']['left']>a['reverse']['right'] and a['near']['right']>a['far']['right']*2 and all(x['peak']<.18 for x in a.values())
  p.locator('#start').click();r['life']=p.evaluate("""async()=>{await ctx.resume();await q.prepare(await(await fetch('suona-bright.wav')).arrayBuffer());let h={x:0,z:0,contacts:0,active:true,energy:1,head:.4},a=[];q.update(0,0,0,0,h);h.contacts=1;q.update(1,0,0,0,h);a.push(q.info());q.stop();h.contacts=2;q.update(2,0,0,0,h);a.push(q.info());h.contacts=3;q.update(32,0,0,0,h);a.push(q.info());q.update(33,0,0,0,h,false);a.push(q.info());q.reset();a.push(q.info());q.dispose();await ctx.close();return a}""")
  a=r['life'];assert a[0]['playing'] and a[0]['starts']==1 and 23<=a[0]['next']<=31 and not a[1]['playing'] and a[1]['starts']==1 and a[2]['playing'] and a[2]['starts']==2 and not a[3]['playing'] and a[4]['starts']==0
  b.close()
 assert not r['errors'];r['pass']=True
finally:(E/'spatial-report.json').write_text(json.dumps(r,indent=2))
