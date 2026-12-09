from pathlib import Path
from playwright.sync_api import sync_playwright
import json, math, os, hashlib
root=Path('rebirth-evidence');root.mkdir(exist_ok=True)
checks=[];errors=[];captures={}
def check(name,value):
 checks.append({'name':name,'pass':bool(value)})
 (root/'progress.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
 assert value,name
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 ctx=browser.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True)
 page=ctx.new_page();page.on('pageerror',lambda e:(errors.append(str(e)),(root/'page-errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2))))
 page.goto('http://127.0.0.1:8766/?qa=1',wait_until='load')
 page.wait_for_function('!!window.__rebirth',timeout=15000)
 def snap():return page.evaluate('__rebirth.inspect()')
 def advance(n=1):page.evaluate(f'__rebirth.advance({n})')
 def shoot(name):
  advance();captures[name]=snap();page.screenshot(path=str(root/(name+'.png')))
  (root/'captures.json').write_text(json.dumps(captures,ensure_ascii=False,indent=2))
 def compare(name):
  # Same exact simulation time, camera, player and original state. B / A / B.
  b=snap();page.screenshot(path=str(root/(name+'-B.png')))
  page.evaluate('__rebirth.setPaperSoul(false)');a=snap();page.screenshot(path=str(root/(name+'-A.png')))
  page.evaluate('__rebirth.setPaperSoul(true)');c=snap();page.screenshot(path=str(root/(name+'-B-restored.png')))
  # Authoritative camera pose is exact; derived target from view-matrix inversion is float32.
  cameras=[v['soul']['camera'] for v in [a,b,c]]
  state_fields=['state','player','paper','door','beam','mirror','mesh','triangles','viewport']
  stable={k:a[k]==b[k]==c[k] for k in state_fields}
  pose=all(cameras[0][k]==cameras[1][k]==cameras[2][k] for k in ['position','rotation','fov'])
  target_error=max(abs(x-y) for v in cameras for x,y in zip(v['target'],cameras[1]['target']))
  art={k:b['soul'][k]==c['soul'][k] for k in ['enabled','paper','guardians']}
  (root/(name+'-comparison.json')).write_text(json.dumps({'A':a,'B':b,'restored':c,'diagnostics':{'stable':stable,'pose':pose,'target_error':target_error,'art':art}},ensure_ascii=False,indent=2))
  check(name+' reversible art-only toggle',all(stable.values()) and pose and target_error<=1e-6 and all(art.values()) and not a['soul']['enabled'])
  return a,b,c
 def axis(key,n):
  page.keyboard.down(key)
  try:advance(n)
  finally:page.keyboard.up(key)
 def go(x,z):
  if x==2.45 and z==-3.3:
   # Approach around the left side if north of the solid bell.
   cur=snap()['player']
   if cur[2]>-3.2:
    if abs(cur[0])>.04:axis('a' if cur[0]>0 else 'd',round(abs(cur[0])/(.025*3.1)))
    cur=snap()['player']
    axis('s',round(abs(z-cur[2])/(.025*3.1)))
  cur=snap()['player']
  for k,d in [('x',x-cur[0]),('z',z-cur[2])]:
   if abs(d)>.04:axis(('d' if d>0 else 'a') if k=='x' else ('w' if d>0 else 's'),round(abs(d)/(.025*3.1)))
  advance()
  a=snap()['player'];check('reachable '+str((x,z)),math.hypot(a[0]-x,a[2]-z)<.13)
 def act():
  check('action available '+str(snap()['state']['phase']),page.locator('#act').is_enabled())
  page.locator('#act').tap();advance(2)
 start=snap();check('real Babylon WebGL',start['engine']['renderer'] and start['active']>50)
 folk_start=page.evaluate('__rebirth.folkInspect()')
 check('historical original textures loaded in actual canvas', [q['source'] for q in folk_start]==['f3896d64a8d9f6989564797f330cafbb28f8d40d0bd64cd8789421e0c34eab39','0e254c8ca60632d1f9cbeab8ee2b04738003a4ddb9b5ea41eef3673c19f7c206'] and all(q['width']==512 and q['height']==960 for q in folk_start) and len({q['doorHash'] for q in folk_start})==2)
 page.evaluate('__rebirth.guardianStudy(true)');page.screenshot(path=str(root/'historical-guardian-sleep-detail.png'));page.evaluate('__rebirth.guardianStudy(false)')
 check('fresh state no forced story',start['state']['phase']==0 and start['state']['bells']==0 and not start['state']['paused'] and not start['visible'])
 shoot('01-arrival')
 check('unawakened paper and guardian are still',all(not q['awake'] for q in start['soul']['paper']) and all(not q['enabled'] and q['painting'] for q in start['soul']['guardians']))
 compare('soul-arrival')
 (root/'initial-state.json').write_text(json.dumps(start,ensure_ascii=False,indent=2))
 print('initial geometry',start['mesh'],start['triangles'],flush=True)
 check('one micro courtyard budget',start['mesh']<=500 and start['triangles']<=160000)
 check('reconstructed bronze has hollow profile and real suspension meshes',start['bell']['shellVertices']>1000 and start['bell']['shellTriangles']>2000 and start['bell']['mouthWall']>.03 and start['bell']['suspensionLoop']>100 and start['bell']['hanger']>0)
 # actual trusted touch joystick; no test teleport
 cdp=ctx.new_cdp_session(page);r=page.locator('#pad').bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2
 page.evaluate("""() => {window.events=[];for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{if(e.target.closest?.('#pad,#act'))window.events.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target.closest('#pad,#act').id})},true)}""")
 cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y-27,'id':1}]});advance(16)
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});advance()
 check('touch joystick actually moves',snap()['player'][2]>start['player'][2]+.4)
 go(2.45,-3.3);check('bell cannot skip clue',snap()['state']['phase']==0 and page.locator('#act').is_disabled())
 axis('w',40);blocked=snap();shoot('bell-solid-contact')
 check('solid bell blocks actual forward movement',blocked['bell']['distance']>=blocked['bell']['radius']-1e-9 and blocked['player'][2]<-3.15 and blocked['bell']['separated'])
 axis('s',5);check('solid bell permits retreat',snap()['player'][2]<blocked['player'][2]-.25)
 go(-1.4,-3.45);act();check('paper clue unlocks bell only',snap()['state']['phase']==1 and snap()['state']['bells']==0)
 shoot('02-paper-clue')
 go(2.45,-3.3);before=snap();act();shoot('03a-first-glance')
 bellSamples=[]
 for _ in range(25):
  advance(2);bellSamples.append(snap()['bell'])
 (root/'bell-sweep.json').write_text(json.dumps(bellSamples,indent=2))
 check('actual ringing bell remains clear of posts and player',min(q['postClear'] for q in bellSamples)>.005 and all(q['separated'] for q in bellSamples) and max(abs(q['angle']) for q in bellSamples)>.03)
 s=snap()
 check('first ring cools scene to second mood',abs(s['mood']['progress']-1)<1e-8 and s['mood']['sun']<start['mood']['sun'] and s['mood']['density']>start['mood']['density'])
 check('first bell changes paper orientation and reveals light',s['state']['phase']==2 and s['state']['bells']==1 and s['beam']==[True,False,False] and any(abs(a-b)>.2 for a,b in zip(s['paper'],before['paper'])))
 shoot('03-paper-awakens')
 a,b,c=compare('soul-awake-paper')
 check('actual painted eye pixels change on first ring',all(q['awake'] for q in b['soul']['paper']) and all(q['eyeHash']!=old['eyeHash'] for q,old in zip(b['soul']['paper'],before['soul']['paper'])) and all(x['eyeHash']!=y['eyeHash'] for x,y in zip(a['soul']['paper'],b['soul']['paper'])))
 check('no guardian detachment at first ring',all(not q['enabled'] for q in b['soul']['guardians']))
 early=captures['03a-first-glance']['soul']['paper'];late=b['soul']['paper']
 check('real gaze change updates eye pixels',any(x['gaze']!=y['gaze'] and x['eyeHash']!=y['eyeHash'] for x,y in zip(early,late)))
 act();check('premature second ring cannot solve',snap()['state']['phase']==2 and snap()['state']['rejected']==1 and snap()['state']['solved']==0 and snap()['door']==[0,0])
 go(-2.45,1.55);act();check('misaligned mirror actual beam',snap()['state']['phase']==2 and snap()['beam']==[False,True,False] and snap()['state']['mirror']==1)
 shoot('04-wrong-light')
 act();check('aligned mirror points to gate',snap()['state']['phase']==3 and snap()['beam']==[False,False,True] and snap()['state']['mirror']==2)
 shoot('05-light-on-gate')
 page.locator('#pause').tap();s=snap();advance(60);v=snap()
 check('pause freezes world and puzzle',s['state']==v['state'] and s['player']==v['player'] and s['door']==v['door'] and s['paper']==v['paper'])
 page.locator('#resume').tap();check('resume preserves position',snap()['player']==s['player'] and not snap()['state']['paused'])
 go(2.45,-3.3);act();shoot('06a-guardian-eyes-onset')
 folk_awake=page.evaluate('__rebirth.folkInspect()')
 (root/'historical-textures.json').write_text(json.dumps({'sleep':folk_start,'awake':folk_awake},indent=2))
 check('historical door eyes restore original image pixels',all(q['doorHash']!=p['doorHash'] and q['eyeHash']!=p['eyeHash'] and q['reliefHash']==p['reliefHash'] for p,q in zip(folk_start,folk_awake)))
 onset=snap();check('second ring detaches both actual folded surfaces',all(q['enabled'] and not q['painting'] and q['depth']>.1 and q['triangles']==192 for q in onset['soul']['guardians']))
 advance(20);a,b,c=compare('soul-guardian-mid')
 check('paper relief moves forward and separates from gate',all(q['position'][2]<old['position'][2] and abs(q['position'][0])>abs(old['position'][0]) for q,old in zip(b['soul']['guardians'],onset['soul']['guardians'])) and 0<b['state']['open']<1)
 page.locator('#pause').tap();gp=snap();advance(60);gq=snap()
 check('detaching guardian pauses exactly',gp['soul']==gq['soul'] and gp['state']==gq['state'] and gp['door']==gq['door'])
 check('atmospheric transition pauses exactly',gp['mood']==gq['mood'])
 page.locator('#resume').tap();advance(80);s=snap()
 check('second correct bell awakens door once',s['state']['phase']==4 and s['state']['bells']==2 and s['state']['solved']==1 and s['state']['open']==1 and min(abs(x) for x in s['door'])>1.3)
 shoot('06-guardian-awakens')
 page.evaluate('__rebirth.guardianStudy(true)');page.screenshot(path=str(root/'historical-guardian-awake-detail.png'));page.evaluate('__rebirth.guardianStudy(false)')
 check('second ring enters third mood with warm focal light',abs(snap()['mood']['progress']-2)<1e-8 and snap()['mood']['gateLight']>.7)
 # All three atmospheric profiles at the same exact scene and gameplay frame.
 natural=snap();moodEvidence=[]
 for i in [0,1,2]:
  page.evaluate(f'__rebirth.setMoodPreview({i})')
  moodEvidence.append(snap());page.screenshot(path=str(root/('mood-'+str(i)+'.png')))
 page.evaluate('__rebirth.setMoodPreview(null)');restored=snap()
 page.screenshot(path=str(root/'mood-restored.png'))
 (root/'mood-comparison.json').write_text(json.dumps({'natural':natural,'profiles':moodEvidence,'restored':restored},ensure_ascii=False,indent=2))
 check('three moods preserve identical original world state',all(all(q[k]==natural[k] for k in ['state','player','paper','door','beam','mirror','mesh','triangles','viewport','soul','bell']) for q in moodEvidence) and restored['mood']==natural['mood'])
 check('three moods have ordered lighting contrast',moodEvidence[0]['mood']['sun']>moodEvidence[1]['mood']['sun']>moodEvidence[2]['mood']['sun'] and moodEvidence[0]['mood']['density']<moodEvidence[1]['mood']['density']<moodEvidence[2]['mood']['density'])
 a,b,c=compare('soul-guardian-open')
 check('open gate retains both folded paper guardians',all(q['enabled'] and q['position'][2]<-.70 and abs(q['position'][0])>1.9 for q in b['soul']['guardians']) and all(not q['enabled'] and q['painting'] for q in a['soul']['guardians']))
 check('cannot ring solved puzzle twice',page.locator('#act').is_disabled())
 go(0,4.1);act();s=snap()
 check('actual conclusion one time',s['state']['phase']==5 and s['state']['ending']==1 and s['state']['finished'] and s['visible'])
 check('conclusion has narrative consequence','阴市' in page.locator('#dialogBody').inner_text())
 shoot('07-ending')
 page.locator('#resume').tap();advance();check('after ending free movement remains available',not snap()['state']['paused'] and snap()['state']['finished'])
 check('no extra geometry created during story',snap()['mesh']==start['mesh'] and snap()['triangles']==start['triangles'])
 for w,h in [(667,375),(844,390),(1280,720)]:
  page.set_viewport_size({'width':w,'height':h});advance(6)
  for sel in ['#act','#pad','#pause']:
   r=page.locator(sel).bounding_box();check(f'{w} {sel} inside viewport',r['x']>=0 and r['y']>=0 and r['x']+r['width']<=w+1 and r['y']+r['height']<=h+1)
  shoot('08-viewport-'+str(w))
 events=page.evaluate('window.events')
 check('trusted real touch events',all(any(e['type']==typ and e['trusted'] and e['pointerType']=='touch' and e['target']==target for e in events) for typ in ['pointerdown','pointerup'] for target in ['pad','act']))
 check('no page errors',not errors)
 end=snap()
 # Actual game-engine close-up at end; no gameplay changes.
 page.evaluate('__rebirth.bellStudy(true)');page.screenshot(path=str(root/'bell-reconstructed-detail.png'))
 page.evaluate('__rebirth.bellStudy(false)');restored=snap()
 check('bronze detail camera restores original view',all(restored[k]==end[k] for k in ['state','player','paper','door','beam','mirror','mesh','triangles','viewport']) and restored['soul']['camera']['position']==end['soul']['camera']['position'] and max(abs(a-b) for a,b in zip(restored['soul']['camera']['rotation'],end['soul']['camera']['rotation']))<1e-6)
 # clean reload; no hidden durable progression
 page.reload(wait_until='load');page.wait_for_function('!!window.__rebirth')
 check('restart new journey',snap()['state']['phase']==0 and snap()['state']['ending']==0 and snap()['door']==[0,0])
 (root/'results.json').write_text(json.dumps({'checks':checks,'start':start,'end':end,'events':events,'errors':errors,'note':'Real browser and real input; deterministic step; software WebGL not mobile GPU'},ensure_ascii=False,indent=2))
 print(json.dumps({'passed':len(checks),'geometry':[start['mesh'],start['triangles']],'engine':start['engine']},ensure_ascii=False))
 # Verify the actual independent single-file build, not only the HTTP split version.
 standalone=browser.new_page(viewport={'width':844,'height':390})
 standalone_errors=[];standalone.on('pageerror',lambda e:standalone_errors.append(str(e)))
 standalone.goto(Path('REBIRTH-I-PLAYABLE.html').resolve().as_uri()+'?qa=1',wait_until='load')
 standalone.wait_for_function('!!window.__rebirth',timeout=15000)
 standalone.evaluate('__rebirth.advance(2)')
 local=standalone.evaluate('__rebirth.inspect()')
 check('standalone offline real WebGL starts same scene',local['mesh']==start['mesh'] and local['triangles']==start['triangles'] and local['engine']['renderer'] and not standalone_errors)
 check('standalone historical texture bytes match split runtime',standalone.evaluate('__rebirth.folkInspect()')==folk_start)
 standalone.screenshot(path=str(root/'09-standalone-offline.png'))
 (root/'standalone.json').write_text(json.dumps({'state':local,'errors':standalone_errors},ensure_ascii=False,indent=2))
 (root/'results.json').write_text(json.dumps({'checks':checks,'start':start,'end':end,'events':events,'errors':errors,'note':'Real browser and real input; deterministic step; software WebGL not mobile GPU'},ensure_ascii=False,indent=2))
 browser.close()
