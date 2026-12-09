from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math,wave,array,hashlib
out=Path(__file__).resolve().parent.parent/'evidence';out.mkdir(exist_ok=True);checks=[];metrics={}
def check(name,v):
 checks.append({'test':name,'pass':bool(v)});(out/'foley-results.json').write_text(json.dumps({'checks':checks,'metrics':metrics},indent=2));assert v,name
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()')
 state=lambda:pg.evaluate('qa.inspect()')
 for id in ['jump','land','startle','rooster','flap','hen','hatch','shell','dog','cat','knock','crow']:
  a=pg.evaluate('(id)=>qa.fxPCM(id)',id);pcm=array.array('h',[round(max(-1,min(1,x))*32767) for x in a]);peak=max(map(abs,a));rms=math.sqrt(sum(x*x for x in a)/len(a))
  with wave.open(str(out/('foley-'+id+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(22050);w.writeframes(pcm.tobytes())
  metrics[id]={'peak':peak,'rms':rms,'sha256':hashlib.sha256(pcm.tobytes()).hexdigest()}
  check(id+' valid PCM',.01<rms<.8 and .05<peak<1 and abs(a[0])<1e-6 and abs(a[-1])<.02)
 check('distinct waveforms',len({v['sha256'] for v in metrics.values()})==12)
 near=pg.evaluate('qa.fxSpatial(0,0)');left=pg.evaluate('qa.fxSpatial(-3,0)');right=pg.evaluate('qa.fxSpatial(3,0)');far=pg.evaluate('qa.fxSpatial(12,0)')
 check('distance and stereo',near['gain']==1 and 0<left['gain']<1 and left['pan']<0<right['pan'] and far['gain']==0)
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();pg.wait_for_function("qa.inspect().sound.context==='running'")
 def advance(n):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 advance(1);pg.evaluate('qa.jump()');q=pg.evaluate('qa.fxProbe(150)');metrics['liveJump']=q
 check('actual jump accepted and audible',state()['fx']['played'].get('jump')==1 and q['rms']>.001)
 advance(16);q=pg.evaluate('qa.fxProbe(130)');metrics['liveLand']=q;check('actual landing audible',state()['fx']['played'].get('land')==1 and q['rms']>.001)
 for i in range(1000):advance(1)
 s=state();check('natural ecology events',s['fx']['seen'].get('hen',0)>0 and s['fx']['seen'].get('hatch',0)>0 and s['fx']['seen'].get('shell',0)>0)
 check('voice cap',s['fx']['peak']<=6 and s['fx']['cached']<=11)
 pg.locator('#menuOpen').tap();advance(1);check('menu releases transient sounds',state()['fx']['voices']==0)
 pg.locator('#soundMode').tap();pg.locator('#menuClose').tap();advance(20);before=state()['fx']['played'].get('jump',0);pg.evaluate('qa.jump()');check('mute blocks new foley',state()['fx']['played'].get('jump',0)==before)
 pg.locator('#menuOpen').tap();pg.locator('#soundMode').tap();pg.locator('#advancedToggle').tap();pg.locator('#reset').tap();pg.locator('#resetConfirm').tap();pg.locator('#introSkip').tap();check('restart clears foley',state()['fx']['voices']==0 and not state()['fx']['seen'])
 check('no runtime errors',not errors);b.close()
print(checks,metrics)
