from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,wave,array,hashlib,json,math
out=Path(__file__).resolve().parent.parent/'evidence';out.mkdir(exist_ok=True);checks=[];metrics={}
def check(n,v):
 checks.append({'test':n,'pass':bool(v)})
 (out/'sound-results.json').write_text(json.dumps({'checks':checks,'metrics':metrics},indent=2))
 assert v,n
def pcm(raw):
 import io
 with wave.open(io.BytesIO(raw)) as w:
  assert w.getnchannels()==2 and w.getsampwidth()==2 and w.getframerate()==22050
  a=array.array('h',w.readframes(w.getnframes()));return a,w.getnframes()
def stats(a):return {'rms':math.sqrt(sum(x*x for x in a)/len(a))/32767,'peak':max(abs(x) for x in a)/32767}
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()')
 state=lambda:pg.evaluate('qa.inspect()')
 # This original audio scenario explicitly exercises the modal chapter transition.
 # The full journey separately verifies the soft transition with the workflow env.
 pg.evaluate('qa.setChapterPrompts(true)')
 check('silent before gesture',not state()['sound']['unlocked'] and state()['sound']['voices']==0)
 for k in range(1,6):
  raw=base64.b64decode(pg.evaluate('(k)=>qa.soundRender(k,2)',k));a,n=pcm(raw);half=len(a)//2;m=stats(a);m['duration']=n/22050/2;m['sha256']=hashlib.sha256(raw).hexdigest();m['seam']=max(abs(a[half+i]-a[half-2+i])/32767 for i in range(2));metrics[str(k)]=m
  check('scene %d PCM nonzero and unclipped'%k,.005<m['rms']<.25 and .03<m['peak']<.95)
  check('scene %d seamless repeated loop'%k,a[:half]==a[half:] and m['seam']<.015)
  # Store one actual loop as portable WAV.
  with wave.open(str(out/('sound-scene-%d.wav'%k)),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(22050);w.writeframes(a[:half].tobytes())
 check('five independent scores',len({m['sha256'] for m in metrics.values()})==5)
 muted,_=pcm(base64.b64decode(pg.evaluate('qa.soundRender(1,1,true)')));check('offline mute zero PCM',not any(muted))
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();pg.wait_for_function("qa.inspect().sound.context==='running'")
 def advance(n=1):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 def probe():return pg.evaluate('qa.soundProbe()')
 advance();pg.wait_for_timeout(1100);check('trusted gesture real audio',state()['sound']['unlocked'] and state()['sound']['scene']==1 and state()['sound']['voices']==2 and probe()['rms']>.003)
 pg.locator('#menuOpen').tap();advance();pg.wait_for_timeout(650);check('menu audio fades',probe()['rms']<.0005)
 pg.locator('#soundMode').tap();pg.locator('#menuClose').tap();advance();pg.wait_for_timeout(650);check('actual master mute',probe()['rms']<.0001 and state()['sound']['master']<.001)
 pg.locator('#menuOpen').tap();pg.locator('#soundMode').tap();pg.locator('#menuClose').tap();advance();pg.wait_for_timeout(650);check('unmute no duplicate loops',probe()['rms']>.003 and state()['sound']['voices']==2 and state()['sound']['starts']==1)
 def move(x,z):
  for _ in range(5):
   s=state();px,_,pz=s['player'];speed=2.8 if s['stage']==0 or s['room']['inside'] else 3.35
   for key,delta in [('d' if x>px else 'a',abs(x-px)),('s' if z>pz else 'w',abs(z-pz))]:
    if delta>.08:pg.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[key,round(delta/speed/.05)])
 for item in state()['items']:move(item['x'],item['z'])
 move(.35,-8.2);check('natural chapter transition',state()['mode']=='evolve');pg.locator('#modalGo').tap();advance();check('real crossfade starts',state()['sound']['scene']==2 and state()['sound']['voices']==4 and state()['sound']['fade'])
 pg.wait_for_timeout(1100);advance();check('old loop released',state()['sound']['voices']==2 and not state()['sound']['fade'] and state()['sound']['cached']<=2 and probe()['rms']>.003)
 pg.locator('#menuOpen').tap();pg.locator('#advancedToggle').tap();pg.locator('#reset').tap();pg.locator('#resetCancel').tap();advance();check('cancel restart retains soundtrack',state()['sound']['scene']==2 and state()['sound']['starts']==2)
 pg.locator('#menuOpen').tap();pg.locator('#advancedToggle').tap();pg.locator('#reset').tap();pg.locator('#resetConfirm').tap();pg.locator('#introSkip').tap();advance();check('confirmed restart clears old loops',state()['sound']['scene']==1 and state()['sound']['voices']==2)
 check('no errors',not errors);b.close()
(out/'sound-results.json').write_text(json.dumps({'checks':checks,'metrics':metrics,'errors':errors},indent=2));print(checks);print(metrics)
