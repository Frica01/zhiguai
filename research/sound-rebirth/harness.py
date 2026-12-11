import json,pathlib,sys,shutil
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');kind=sys.argv[1];shutil.copy('research/sound-rebirth/mixer.js',E/'mixer.js')
(E/'index.html').write_text('<!doctype html><meta charset=utf-8><button id=start>start</button><script src=mixer.js></script><script>start.onclick=()=>{window.ctx=new AudioContext();window.master=ctx.createGain();master.gain.value=.18;master.connect(ctx.destination);window.wind=ctx.createGain();wind.connect(master);window.m=new NightSoundscape(ctx,master,wind);ctx.resume()}</script>')
out={'track':kind,'errors':[]}
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--disable-dev-shm-usage'])
  p=b.new_page();p.on('pageerror',lambda e:out['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/index.html')
  if kind=='mix':
   out['render']=p.evaluate("""async()=>{let rows=[];for(let k of ['A','B','C']){for(let zone of ['road','paper','hall','rest']){let c=new OfflineAudioContext(1,24000*4,24000),a=c.createGain(),w=c.createGain();a.gain.value=.18;a.connect(c.destination);w.connect(a);let m=new NightSoundscape(c,a,w);await m.prepare(await (await fetch(k+'-stem.wav')).arrayBuffer());m.start();m.scene(zone);let r=await c.startRendering(),d=r.getChannelData(0).slice(24000);rows.push({k,zone,...m.info(),rms:Math.sqrt(d.reduce((a,v)=>a+v*v,0)/d.length),peak:d.reduce((a,v)=>Math.max(a,Math.abs(v)),0)});m.dispose()}}return rows}""")
   for k in 'ABC':
    a={x['zone']:x for x in out['render'] if x['k']==k};assert a['road']['rms']>a['hall']['rms']>a['paper']['rms']>a['rest']['rms']>0
    assert all(x['peak']<.2 for x in a.values())
  else:
   p.locator('#start').click()
   out['life']=p.evaluate("""async()=>{let rows=[];await ctx.resume();await m.prepare(await (await fetch('A-stem.wav')).arrayBuffer());m.scene('road');rows.push({start:m.start(),duplicate:m.start(),...m.info()});await ctx.suspend();rows.push({state:ctx.state,...m.info()});await ctx.resume();master.gain.value=0;rows.push({state:ctx.state,...m.info()});master.gain.value=.18;m.musicLevel(0);rows.push(m.info());m.musicLevel(1);m.stop();m.start();rows.push(m.info());m.dispose();rows.push({restart:m.start(),...m.info()});await ctx.close();return rows}""")
   a=out['life'];assert a[0]['start'] and not a[0]['duplicate'] and a[0]['starts']==1 and a[1]['state']=='suspended' and a[2]['state']=='running' and a[2]['master']==0 and a[3]['target']==0 and a[4]['starts']==2 and a[5]['closed'] and not a[5]['playing'] and not a[5]['restart']
  b.close()
 assert not out['errors'];out['pass']=True
finally:(E/(kind+'-report.json')).write_text(json.dumps(out,indent=2))
