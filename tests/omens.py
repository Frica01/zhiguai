from harness import launch_browser,load_game
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
E=Path('omen-evidence');E.mkdir(exist_ok=True)
checks=[];trace=[]
def check(n,v):
 checks.append({'test':n,'pass':bool(v)});(E/'checks.json').write_text(json.dumps(checks,indent=2));assert v,n
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 load_game(pg);pg.evaluate('qa.stop()');pg.locator('#modalGo').tap();pg.locator('#introSkip').tap()
 state=lambda:pg.evaluate('qa.inspect()')
 def advance(n=1):
  pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
  q=state();trace.append({'clock':q['moonWild']['clock'] if q['moonWild'] else None,'omen':q['moonWild']['omen'] if q['moonWild'] else None,'player':q['player'],'meshes':q['meshes'],'triangles':q['triangles'],'total':q['total'],'toast':pg.locator('#toast').inner_text()});(E/'trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2));return q
 def run(k,n):pg.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[k,n])
 def move(x,z):
  for _ in range(4):
   q=state();px,_,pz=q['player']
   if abs(px-x)>.08:run('d' if x>px else 'a',round(abs(x-px)/.14))
   if abs(pz-z)>.08:run('s' if z>pz else 'w',round(abs(z-pz)/.14))
 def shot(n):
  pg.evaluate('qa.draw()');pg.screenshot(path=str(E/(n+'.png')))
 def omen():return state()['moonWild']['omen']
 def cue(phase,text,name):
  for _ in range(180):
   if pg.locator('#toast').inner_text()==text and any(x['phase']==phase for x in omen()['shown']):break
   advance()
  check(phase+' actual visible cue',pg.locator('#toast').inner_text()==text and pg.locator('#toast').is_visible() and pg.locator('#toast').evaluate("(e)=>getComputedStyle(e).visibility==='visible'") and omen()['shown'][-1]['phase']==phase)
  shot(name)
 def progress(q):return {k:q[k] for k in ('collected','total','needed','stage','gateReady','lore','memories')}
 q=advance();check('initial WebGL and geometry budget',q['webgl']>=2 and q['triangles']==49984 and q['meshes']==428);check('initial unseen',omen()['phase']=='unseen');shot('01-awakening')
 # Discover the existing real wisp base locations, no teleport or state injection.
 ws=pg.evaluate("""()=>BABYLON.EngineStore.LastCreatedScene.meshes.filter(m=>m.name==='spirit light').map(m=>m.position.asArray())""")
 target=min(ws,key=lambda w:abs(w[0]));x=math.copysign(1.60,target[0]);z=target[2]
 move(x,z);q=advance(8);check('brief approach no early event',omen()['phase']=='unseen')
 before=progress(q)
 q=advance(30);check('dwell activates single wisp encounter',omen()['phase']=='wisp' and omen()['signals']==['wisp'])
 check('encounter grants nothing',progress(q)==before)
 cue('wisp','青光停了一瞬，仿佛正在等你。','02-wisp')
 pg.locator('#menuOpen').tap();frozen=omen();advance(20);check('pause freezes optional event',omen()==frozen);pg.locator('#menuClose').tap()
 # Existing natural flock onset, no new flight or audio source.
 for i in range(500):
  q=advance()
  if omen()['phase']=='crow':break
 check('natural flock advances story',omen()['phase']=='crow' and q['moonWild']['active'] and omen()['signals']==['wisp','crow'])
 check('existing flight count advanced',q['moonWild']['flights']>omen()['flights']);check('light response survives phase advance',0<omen()['responseAge']<3.2);cue('crow','枯枝忽动，寒鸦掠过月色。','03-flock');check('crow cue during actual flock',state()['moonWild']['active'])
 move(1.42,5.75);advance(6);check('guardian brief approach does not complete',omen()['phase']=='crow' and omen()['dwell']<.85);advance(18)
 check('guardian proximity completes once',omen()['phase']=='quiet' and omen()['completed']==1 and omen()['signals']==['wisp','crow','quiet']);cue('quiet','镇墓兽仍在原处。方才的一切，当真只是夜风？','04-guardian');check('all three cues delivered once in order and queue drained',[x['phase'] for x in omen()['shown']]==['wisp','crow','quiet'] and not omen()['queued'] and all(b['clock']-a['clock']>=2.75 for a,b in zip(omen()['shown'],omen()['shown'][1:])))
 end=progress(state());advance(500);check('no repeated event or progression',omen()['completed']==1 and len(omen()['signals'])==3 and len(omen()['shown'])==3 and progress(state())==end)
 check('budget stable all samples',all(r['meshes']==428 and r['triangles']==49984 for r in trace))
 pg.locator('#menuOpen').tap();pg.locator('#advancedToggle').tap();pg.locator('#reset').tap();pg.locator('#resetConfirm').tap();pg.locator('#introSkip').tap();q=advance()
 check('restart clears optional encounter',omen()['phase']=='unseen' and omen()['completed']==0 and omen()['signals']==[] and omen()['shown']==[] and omen()['queued']==[])
 check('no runtime errors',not errors);b.close()
