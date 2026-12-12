import pathlib,json,shutil
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
shutil.copy('research/sound-rebirth/mixer.js',E/'mixer.js')
shutil.copy('_score/lament-stem.wav',E/'lament-stem.wav')
(E/'index.html').write_text('<!doctype html><meta charset=utf-8><script src="mixer.js"></script>')
r={}
with sync_playwright() as w:
 b=w.chromium.launch();p=b.new_page();p.goto('http://127.0.0.1:8769/index.html')
 r['rows']=p.evaluate("""async()=>{let rows=[];for(let zone of ['road','paper','hall','rest']){let c=new OfflineAudioContext(1,24000*36,24000),a=c.createGain(),w=c.createGain();a.gain.value=.18;a.connect(c.destination);w.connect(a);let m=new NightSoundscape(c,a,w);await m.prepare(await(await fetch('lament-stem.wav')).arrayBuffer());m.start();m.scene(zone);let r=await c.startRendering(),d=r.getChannelData(0);rows.push({zone,...m.info(),rms:Math.sqrt(d.reduce((a,v)=>a+v*v,0)/d.length),peak:d.reduce((a,v)=>Math.max(a,Math.abs(v)),0)});m.dispose()}return rows}""")
 b.close()
a={x['zone']:x for x in r['rows']};assert a['road']['rms']>a['hall']['rms']>a['paper']['rms']>a['rest']['rms']>0
assert all(x['peak']<.15 and x['starts']==1 for x in a.values())
r['pass']=True;(E/'mix-lament.json').write_text(json.dumps(r,indent=2))
