from harness import load_game, browser_args, launch_browser
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math,os
soft=os.environ.get('ZHIGUAI_CHAPTER_PROMPTS')=='soft'
order=os.environ.get('ZHIGUAI_RESONANCE_ORDER','cloud')
assert order in ('cloud','stone')
root=Path(__file__).resolve().parent.parent/'evidence'/('soft-chapters-reverse' if soft and order=='stone' else 'soft-chapters' if soft else '')
root.mkdir(parents=True,exist_ok=True)
results=[]
def check(name,x):
 results.append({'test':name,'pass':bool(x)})
 (root/'test-progress.json').write_text(json.dumps({'checks':results,'order':order},ensure_ascii=False,indent=2))
 assert x,name
with sync_playwright() as p:
 browser=launch_browser(p)
 page=browser.new_page(viewport={'width':960,'height':540},has_touch=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 load_game(page);page.wait_for_function('window.qa');page.evaluate('qa.stop()'); page.evaluate('qa.draw()'); page.screenshot(path=str(root/'01-title.png'))
 state=lambda:page.evaluate('qa.inspect()')
 def run(k,n):
  page.evaluate('([k,n])=>{const ch=qa.inspect().chapter;qa.keys(k,true);for(let i=0;i<n;i++){qa.step(.05);if(qa.inspect().chapter!==ch)break;}qa.keys(k,false)}',[k,n])
 def move(x,z):
  ch=state()['chapter']
  for i in range(4):
   px,_,pz=state()['player']; speed=4.25 if state()['stage']>=3 else 3.9 if state()['stage']==2 else 3.35 if state()['stage'] else 2.8
   if abs(px-x)>.12:run('d' if x>px else 'a',round(abs(px-x)/speed/.05))
   if state()['chapter']!=ch or state()['mode']!='playing':break
   px,_,pz=state()['player'];
   if abs(pz-z)>.12:run('w' if z<pz else 's',round(abs(pz-z)/speed/.05))
   if state()['mode']!='playing' or state()['chapter']!=ch:break
 check('title',state()['mode']=='title');check('chapter preference',state()['ux']['chapterPrompts']==(not soft));page.locator('#modalGo').click();check('intro entered',state()['mode']=='intro');page.evaluate('for(let i=0;i<130;i++)qa.step(.05)');check('start',state()['chapter']==1 and state()['mode']=='playing')
 night0=state()['moonWild'];check('moon wilderness scale and bounded flock',night0['extent']==320 and len(night0['birds'])==5 and len(night0['trees'])>=3)
 check('haunted enlarged horizon and grounded replacement assets',night0['dress']['trees']>=3 and night0['dress']['graves']==9 and len(night0['dress']['perched'])==5 and all(p['enabled'] for p in night0['dress']['perched']) and state()['triangles']<=50000)
 page.wait_for_function("qa.inspect().moonWild.guardian.textureReady",timeout=15000)
 art0=state()['moonWild']['guardian'];cam0=state()['camera'];pos0=state()['player']
 check('exact hybrid GLB runtime texture and UV',art0['asset']=='afff30f8aadde2dca207a9cae8288a9db01f64a51266448453884edfc4b294b7' and art0['uvCount']==6000 and art0['textureSize']['width']==1024 and art0['textureSize']['height']==1024)
 (root/'guardian-samples.json').write_text(json.dumps({'rest':art0,'total':{k:state()[k] for k in ('meshes','triangles')}},indent=2))
 check('guardian source model finite indices area and budget',art0['source']=='MET-1979.438' and art0['finite'] and art0['validIndices'] and art0['nondegenerate'] and art0['triangles']==1000 and art0['meshes']==1 and state()['triangles']<=50000 and state()['meshes']<=700)
 check('guardian ground contact and off-path',abs(min(b['min'][1] for b in art0['bounds']))<.025 and min(b['min'][0] for b in art0['bounds'])>1.8)
 for angle in ['front','side']:
  page.evaluate('(v)=>qa.guardianDetail(v)',angle);page.evaluate('qa.draw()');page.screenshot(path=str(root/('real-guardian-'+angle+'.png')))
 page.evaluate("qa.guardianDetail('restore')");check('guardian detail restores original camera and player',state()['camera']==cam0 and state()['player']==pos0)
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'rebirth-moon-before-gust.png'))
 page.evaluate('for(let i=0;i<110;i++)qa.step(.05)');night1=state()['moonWild'];check('gust bends trees without moving roots',night1['gust']>.1 and any(a['rotation']!=b['rotation'] for a,b in zip(night0['trees'],night1['trees'])) and all(a['position']==b['position'] for a,b in zip(night0['trees'],night1['trees'])))
 check('actual crow flight triggered once',night1['active'] and night1['flights']==1 and all(b['enabled'] for b in night1['birds']) and state()['fx']['seen'].get('crow')==1)
 check('perched flock hides during existing flight',not any(p['enabled'] for p in night1['dress']['perched']))
 art1=state()['moonWild']['guardian'];check('guardian fictional eye glow follows actual wind and root fixed',art1['glow']>.05 and art1['root']==art0['root'] and art1['bounds']==art0['bounds'] and art1['emissive']!=art0['emissive'])
 page.evaluate("qa.guardianDetail('front')");page.evaluate('qa.draw()');page.screenshot(path=str(root/'real-guardian-gust.png'));page.evaluate("qa.guardianDetail('restore')")
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'rebirth-moon-flight.png'))
 moon_evidence={'before':night0,'flight':night1,'geometry':{k:state()[k] for k in ('meshes','triangles')},'fx':state()['fx']}
 # Use real camera input for a lower-angle view of the moon and landscape.
 page.mouse.move(480,260);page.mouse.down();page.mouse.move(480,190,steps=8);page.mouse.up()
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'rebirth-moon-low-angle.png'))
 moon_evidence['lowAngleCamera']=state()['camera'];page.locator('#viewReset').click()
 page.locator('#menuOpen').click();paused=state()['moonWild'];page.evaluate('for(let i=0;i<20;i++)qa.step(.05)');check('moon wilderness pauses',state()['moonWild']==paused);page.locator('#menuClose').click()
 crow=page.evaluate("qa.fxPCM('crow')");check('crow synthetic PCM nonzero and bounded',.01<math.sqrt(sum(v*v for v in crow)/len(crow))<.8 and .05<max(map(abs,crow))<1)
 page.evaluate('for(let i=0;i<150;i++)qa.step(.05)');check('flock leaves without lingering nodes',not state()['moonWild']['active'] and not any(b['enabled'] for b in state()['moonWild']['birds']))
 check('perched flock returns after flight',all(p['enabled'] for p in state()['moonWild']['dress']['perched']))
 art2=state()['moonWild']['guardian'];(root/'guardian-samples.json').write_text(json.dumps({'rest':art0,'gust':art1,'after':art2,'total':{k:state()[k] for k in ('meshes','triangles')}},indent=2))
 check('guardian glow returns to zero after gust',art2['glow']==0 and art2['emissive']==art0['emissive'] and art2['bounds']==art0['bounds'])
 moon_evidence['after']=state()['moonWild'];moon_evidence['geometryAfter']={k:state()[k] for k in ('meshes','triangles')}
 (root/'rebirth-moon-samples.json').write_text(json.dumps(moon_evidence,indent=2))
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'rebirth-moon-after-flight.png'))
 move(-1.42,5.7);page.evaluate('qa.step(.05)');check('coffin observation range',state()['near']=='coffin');page.locator('#interact').click();check('coffin memory recorded',state()['memories']==['coffin']);page.locator('#interact').click();check('memory idempotent',len(state()['memories'])==1)
 check('coffin lore',state()['lore']==['coffin-custom'])
 def optional_site(id):
  for j in range(6):
   a=next(s for s in state()['loreSites'] if s['id']=='lore:'+id);x,_,z=a['position'];move(max(-1.58,min(1.58,x)),z);page.evaluate('qa.step(.05)')
   if state()['near']=='lore:'+id:
    before=state();page.locator('#interact').click();after=state();check('optional lore '+id,id in after['lore'] and before['memories']==after['memories'] and before['total']==after['total'] and before['collected']==after['collected']);return
  raise AssertionError('unreachable lore '+id)
 # Optional NPC journey, with actual key navigation and no coordinate injection.
 def npc_at(id):
  return next(v for v in state()['npc']['actors'] if v['id']==id)
 def visit_npc(id):
  for _ in range(5):
   x,_,z=npc_at(id)['position'];move(math.copysign(1.61,x),z);page.evaluate('qa.step(.05)')
   if state()['near']=='npc:'+id:return
  raise AssertionError('NPC not reachable: '+id)
 def talk_npc(id):
  visit_npc(id);before=state();page.locator('#interact').click();check('dialogue opens '+id,state()['npc']['dialogue']['id']==id)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/('npc-'+id+'.png')))
  run('w',20);check('dialogue input isolated '+id,state()['player']==before['player'] and state()['elapsed']==before['elapsed'])
  for _ in range(4):
   if not state()['npc']['dialogue']:break
   page.locator('#npcNext').click()
  after=state();check('dialogue closes '+id,after['npc']['dialogue'] is None and after['npc']['talks'][id]>=1 and after['memories']==before['memories'] and after['total']==before['total'])

 optional_site('foxfire');optional_site('rooster')
 page.locator('#menuOpen').click();page.locator('#lorePeek').click();check('book three unlocked',page.locator('#loreCount').inner_text()=='3 / 12 篇' and page.locator('#loreList button:enabled').count()==3);page.locator('[data-lore="coffin-custom"]').click();check('prior entry and source',page.locator('#loreTitle').inner_text()=='棺与葬俗' and page.locator('#loreSource a').count()==1);check('coffin fictional note and fact source preserved','荒山手记 · 原创虚构' in page.locator('#hauntedStoryNote').inner_text() and '丧葬器物' in page.locator('#loreBody').inner_text());page.locator('[data-lore="foxfire"]').click();check('foxfire fictional note isolated','青光在坟间浮动' in page.locator('#hauntedStoryNote').inner_text());page.locator('[data-lore="rooster"]').click();check('rooster fictional note isolated','鸡鸣是黑夜将尽' in page.locator('#hauntedStoryNote').inner_text());page.wait_for_function("document.querySelector('#roosterLorePhoto img')?.complete && document.querySelector('#roosterLorePhoto img').naturalWidth===512");check('real rooster image decoded',page.locator('#roosterLorePhoto img').count()==1 and page.locator('#roosterLorePhoto img').evaluate("(e)=>e.naturalHeight") ==512);check('real source and original culture source preserved',page.locator('#roosterLorePhoto a').get_attribute('href')=='https://commons.wikimedia.org/wiki/File:Rooster_-_Public_Domain.jpg' and page.locator('#loreSource a[href*="metmuseum"]').count()==1 and 'CC0' in page.locator('#roosterLorePhoto').inner_text());page.locator('#roosterLorePhoto').scroll_into_view_if_needed();page.evaluate('qa.draw()');page.screenshot(path=str(root/'rooster-real-lore.png'));page.locator('[data-lore="coffin-custom"]').click();check('rooster photo isolated from coffin',page.locator('#roosterLorePhoto').count()==0)
 before=state()['player'];run('w',20);check('reading freezes gameplay',state()['player']==before);page.evaluate('qa.draw()');page.screenshot(path=str(root/'lore-graveyard.png'));page.locator('#loreClose').click()
 prev=state()['player'];move(1.42,5.75);page.evaluate('qa.step(.05)');check('natural tomb guardian observation range',state()['near']=='lore:real-guardian')
 before=state();page.locator('#interact').tap();page.wait_for_function("Array.from(document.querySelectorAll('#guardianLorePhotos img')).length===2 && Array.from(document.querySelectorAll('#guardianLorePhotos img')).every(i=>i.complete&&i.naturalWidth>0)")
 after=state();check('guardian lore actual photos and source no progression',not page.locator('#loreCard').is_hidden() and page.locator('#loreTitle').inner_text()=='彩绘陶镇墓兽' and page.locator('#loreSource a').get_attribute('href')=='https://www.metmuseum.org/art/collection/search/44797' and all(before[k]==after[k] for k in ['memories','total','collected','stage','player']))
 check('guardian lore separates fact and fiction','【实】' in page.locator('#loreBody').inner_text() and '【虚】' in page.locator('#loreBody').inner_text());check('guardian fictional note and original photos','风吹过枯枝' in page.locator('#hauntedStoryNote').inner_text() and page.locator('#guardianLorePhotos img').count()==2);check('guardian no rooster image',page.locator('#roosterLorePhoto').count()==0);page.evaluate('qa.draw()');page.screenshot(path=str(root/'guardian-real-lore.png'))
 frozen=state();run('w',20);check('guardian reading freezes world and eye',state()['player']==frozen['player'] and state()['moonWild']==frozen['moonWild']);page.locator('[data-lore="coffin-custom"]').click();check('guardian photos do not leak to other entries',page.locator('#guardianLorePhotos').count()==0);page.locator('#loreClose').click()
 page.evaluate('qa.step(.05)');check('guardian can be observed again',state()['near']=='lore:real-guardian');page.locator('#interact').tap();check('guardian revisit no duplicate unlock',state()['lore'].count('real-guardian')==1);page.locator('#loreClose').click();move(prev[0],prev[2])
 old=state()['living'];page.evaluate('for(let i=0;i<20;i++)qa.step(.05)');check('spirit movement',old!=state()['living']);page.evaluate('qa.draw()');page.screenshot(path=str(root/'08-coffin.png'))
 move(1.55,-8.2);move(.3,-8.2);check('gate locked without all essences',state()['chapter']==1 and state()['mode']=='playing' and not state()['gateReady'])
 for item in state()['items']:
  if not item['taken']:move(item['x'],item['z'])
 check('three essence',state()['collected']==3);check('graveyard npc budget',state()['meshes']<=700 and state()['triangles']<=50000);talk_npc('earth');page.evaluate('qa.draw()');page.screenshot(path=str(root/'02-graveyard.png'))
 page.evaluate('qa.jump(); for(let i=0;i<7;i++)qa.step(.05)'); check('jump airborne',state()['height']>.7);page.evaluate('for(let i=0;i<15;i++)qa.step(.05)')
 move(.35,-8.2);check('first exit',state()['mode']==('playing' if soft else 'evolve') and state()['chapter']==(2 if soft else 1) and state()['stage']==1 and page.locator('#modal').is_hidden()==soft);page.evaluate('qa.draw()');page.screenshot(path=str(root/'03-evolution.png'))
 if not soft:page.locator('#modalGo').click()
 check('moon wilderness released on chapter change',state()['moonWild'] is None)
 check('village start',state()['chapter']==2 and state()['stage']==1 and state()['total']==3 and state()['collected']==0)
 move(-1.42,5.5);page.evaluate('qa.step(.05)');check('well observation range',state()['near']=='well');page.locator('#interact').click();check('memory across chapters',len(state()['memories'])==2);move(1.42,.34);page.evaluate('qa.step(.05)');check('lamp range',state()['near']=='lamp');page.locator('#interact').click();check('all memories',len(state()['memories'])==3);check('village lore',{'well','lamp'}.issubset(state()['lore']))

 # Real lamp reference and an optional cross-chapter narrative link.
 before=state();page.locator('#menuOpen').click();page.locator('#lorePeek').click();page.locator('[data-lore="lamp"]').click()
 page.wait_for_function("document.querySelector('#lanternRealReference img')?.complete && document.querySelector('#lanternRealReference img').naturalWidth>0")
 check('lantern authentic reference decoded offline',page.locator('#lanternRealReference img').evaluate("(e)=>e.src.startsWith('data:image/jpeg;base64,')&&e.naturalWidth<=720&&e.naturalHeight<=720"))
 check('lantern source and fiction distinct',page.locator('#lanternRealReference a').get_attribute('href')=='https://www.metmuseum.org/art/collection/search/36442' and '1991.340' in page.locator('#lanternRealReference').inner_text() and '原创虚构' in page.locator('#lanternMemoryNote').inner_text())
 check('lantern remembers actually unlocked guardian','镇墓兽' in page.locator('#lanternMemoryNote').inner_text() and page.locator('#lanternRecallGuardian').count()==1)
 page.locator('#lanternRealReference').scroll_into_view_if_needed();page.screenshot(path=str(root/'lantern-real-reference.png'))
 page.locator('#lanternRecallGuardian').scroll_into_view_if_needed();page.screenshot(path=str(root/'lantern-story-link.png'));page.locator('#lanternRecallGuardian').tap()
 check('lantern recall navigates existing guardian entry',page.locator('#loreTitle').inner_text()=='彩绘陶镇墓兽' and page.locator('#guardianLorePhotos img').count()==2 and page.locator('#lanternRealReference').count()==0 and page.locator('#lanternMemoryNote').count()==0)
 page.locator('[data-lore="well"]').click();check('lantern reference isolated from well',page.locator('#lanternRealReference').count()==0 and page.locator('#lanternMemoryNote').count()==0)
 page.locator('[data-lore="lamp"]').click();check('lantern revisit no duplicate panel',page.locator('#lanternRealReference').count()==1 and page.locator('#lanternMemoryNote').count()==1)
 page.locator('#loreClose').click();after=state();check('lantern recall preserves real progress and position',all(before[k]==after[k] for k in ['player','chapter','stage','total','collected','memories','lore','meshes','triangles']))
 check('village npc budget',state()['meshes']<=700 and state()['triangles']<=50000)
 old_watch=npc_at('watch')['position'];page.evaluate('for(let i=0;i<30;i++)qa.step(.05)');check('watchman autonomous patrol',npc_at('watch')['position']!=old_watch)
 # Locked chest first, then optional NPC conversations and a one-time gift.
 move(-1.61,-6.45);page.evaluate('qa.step(.05)');check('secret chest reachable',state()['near']=='npc:chest');page.locator('#interact').click();check('chest locked without key',not state()['npc']['key'] and not state()['npc']['opened']);page.locator('#npcNext').click()
 talk_npc('granny');talk_npc('watch');check('unique key granted',state()['npc']['key'] and not state()['npc']['opened'])
 talk_npc('watch');check('repeat dialogue no duplicate key',state()['npc']['key'] and state()['npc']['talks']['watch']==2)
 move(-1.61,-6.45);page.evaluate('qa.step(.05)');page.locator('#interact').click();check('chest consumes key once',not state()['npc']['key'] and state()['npc']['opened']);page.locator('#npcNext').click();page.locator('#npcNext').click()
 page.evaluate('for(let i=0;i<30;i++)qa.step(.05)');check('actual chest opens and reveals gift',state()['npc']['chest']['angle']>1.2 and state()['npc']['chest']['gift']);page.evaluate('qa.draw()');page.screenshot(path=str(root/'npc-secret-gift.png'))
 page.locator('#interact').click();page.locator('#npcNext').click();check('gift idempotent',state()['npc']['opened'] and not state()['npc']['key'])

 page.evaluate('qa.draw()');page.screenshot(path=str(root/'04-village.png'))
 page.locator('#menuOpen').click();page.locator('#pause').click();before=state()['player'];run('w',20);check('pause freezes movement',state()['player']==before);page.locator('#modalGo').click();check('resume',state()['mode']=='playing')
 for item in state()['items']:move(item['x'],item['z'])
 check('village collect',state()['collected']==2 and state()['total']==5);move(.35,-8.2);check('second chapter exit',state()['mode']==('playing' if soft else 'evolve') and state()['chapter']==(3 if soft else 2) and state()['total']==5 and page.locator('#modal').is_hidden()==soft);page.evaluate('qa.draw()');page.screenshot(path=str(root/'05-village-exit.png'))
 if not soft:page.locator('#modalGo').click()
 check('forest start preserves white form',state()['chapter']==3 and state()['stage']==1 and state()['total']==5 and state()['collected']==0 and len(state()['memories'])==3)
 check('no essence grind',state()['items']==[]);check('forest mesh budget',state()['meshes']<=700 and state()['triangles']<=50000)
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'12-forest-entry.png'))
 omen_entry=state()['forest']['omens'];check('twelve actual forest omens',len(omen_entry)==12)
 page.evaluate('for(let i=0;i<20;i++)qa.step(.05)');check('forest omens drift before encounter',state()['forest']['omens']!=omen_entry)
 move(.35,-8.2);check('forest gate locked before encounter',state()['mode']=='playing' and not state()['gateReady'])
 for i,(x,z) in enumerate([(0.65,3.5),(-0.65,-0.8),(0.55,-5.7)]):
  move(x,z);page.evaluate('for(let i=0;i<120;i++)qa.step(.05)')
  q=state();check('spirit trust '+str(i),q['forest']['index']==i and q['forest']['state']=='trust' and q['near']=='mountain-spirit-'+str(i))
  if i==1:check('bridge surface contact',abs(q['player'][1]-q['forest']['bridgeHeight'])<.00001 and q['player'][1]>.20)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/f'1{3+i}-forest-encounter.png'))
  page.locator('#interact').click();check('one encounter only '+str(i),state()['collected']==i+1 and len(state()['forest']['journey'])==i+1)
  page.evaluate("document.getElementById('interact').click()");check('encounter idempotent '+str(i),state()['collected']==i+1)
  if i<2:check('no premature evolution '+str(i),state()['stage']==1 and not state()['gateReady'])
 page.evaluate('for(let i=0;i<100;i++)qa.step(.05)');omen_final=state()['forest']['omens'];check('forest omens reveal the original gate',len(omen_final)==12 and all(1.60<abs(x)<2.60 and -8.1<z<-6.4 and .5<y<1.4 for x,y,z in omen_final));page.evaluate('qa.draw()');page.screenshot(path=str(root/'rebirth-forest-gate-omens.png'))
 optional_site('bamboo');check('forest lore',{'bamboo','mountain-spirit'}.issubset(state()['lore']));check('green evolution',state()['stage']==2 and state()['gateReady'] and state()['forest']['state']=='departed' and len(state()['memories'])==6 and state()['total']==5)
 page.evaluate('qa.jump();for(let i=0;i<7;i++)qa.step(.05)');check('green jump increased',state()['height']>1.10);page.evaluate('qa.draw()');page.screenshot(path=str(root/'16-green-evolution.png'));page.evaluate('for(let i=0;i<15;i++)qa.step(.05)')
 move(.35,-8.2);check('forest exit',state()['mode']==('playing' if soft else 'evolve') and state()['chapter']==(4 if soft else 3) and state()['stage']==2 and page.locator('#modal').is_hidden()==soft);page.evaluate('qa.draw()');page.screenshot(path=str(root/'17-world3-ending.png'))
 if not soft:page.locator('#modalGo').click()
 check('temple starts green',state()['chapter']==4 and state()['stage']==2 and state()['total']==5 and len(state()['memories'])==6)
 check('temple fresh spawn before first seal',state()['player'][2]>state()['temple']['walls'][0]['z'] and state()['temple']['passed']==0);check('temple no grind',state()['items']==[]);check('temple mesh budget',state()['meshes']<=700 and state()['triangles']<=50000)
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'18-temple-entry.png'))
 # Natural traversal with direct deterministic key steps, no coordinate injection.
 def advance(n=1):page.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.025)}',n)
 def phase(i,name):
  for _ in range(180):
   if state()['temple']['walls'][i]['phase']==name:return
   advance(1)
  raise AssertionError('phase '+name+' '+json.dumps({'player':state()['player'],'temple':state()['temple'],'mode':state()['mode']},ensure_ascii=False))
 def cross(i,jump=False):
  z=state()['temple']['walls'][i]['z']
  move(.30,z+.32)
  if jump:
   phase(i,'active');page.evaluate('qa.jump()');advance(12)
  else:phase(i,'safe')
  page.evaluate("qa.keys('w',true)");advance(8);page.evaluate("qa.keys('w',false)")
  check('formation crossing '+str(i),state()['temple']['passed']==i+1)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/f'2{i}-formation.png'))
 # Intentional active collision must not advance.
 move(.30,3.35);phase(0,'active');before=state()['temple']['blocked'];page.evaluate("qa.keys('w',true)");advance(8);page.evaluate("qa.keys('w',false)")
 check('active seal blocks grounded hero',state()['temple']['passed']==0 and state()['temple']['blocked']>before and state()['player'][2]>=3.0)
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'19-active-block.png'))
 cross(0);cross(1,True);cross(2)
 check('safe and jumping routes',state()['temple']['history'][0]['phase']=='safe' and state()['temple']['history'][1]['phase']=='active' and state()['temple']['history'][1]['height']>=.9)
 move(.35,-8.2);check('temple gate locked before dialogue',state()['mode']=='playing' and not state()['gateReady'])
 move(.35,-5.55);page.evaluate('qa.jump()');advance(12);check('priest startled',state()['temple']['state']=='startled' and state()['temple']['startled'])
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'23-priest-startled.png'))
 check('priest interaction',state()['near']=='priest');page.locator('#interact').click();check('all eight lore across chapters',len(state()['lore'])==10 and 'earth-guardian' in state()['lore']);page.locator('#menuOpen').click();page.locator('#lorePeek').click();check('all eight plus land selectable',page.locator('#loreList button:enabled').count()==10);page.locator('[data-lore="talisman"]').click();check('no haunted note leak to later chapter',page.locator('#hauntedStoryNote').count()==0);check('no rooster photo leak to later lore',page.locator('#roosterLorePhoto').count()==0);page.evaluate('qa.draw()');page.screenshot(path=str(root/'lore-complete.png'));page.locator('#loreClose').click();check('hair evolution',state()['stage']==3 and state()['temple']['encounter'] and state()['gateReady'] and len(state()['memories'])==7 and state()['total']==5)
 page.evaluate("document.getElementById('interact').click()");check('priest idempotent',len(state()['memories'])==7)
 advance(40);page.evaluate('qa.jump()');advance(14);check('hair jump increased',state()['height']>1.35);page.evaluate('qa.draw()');page.screenshot(path=str(root/'24-hair-evolution.png'));advance(40)
 move(.35,-8.2);check('fourth chapter ending',state()['mode']==('playing' if soft else 'evolve') and state()['chapter']==(5 if soft else 4) and state()['stage']==3 and page.locator('#modal').is_hidden()==soft);page.evaluate('qa.draw()');page.screenshot(path=str(root/'25-world4-ending.png'))
 page.set_viewport_size({'width':844,'height':390})
 page.wait_for_function("qa.inspect().display.width===844 && qa.inspect().display.height===390")
 if not soft:page.locator('#modalGo').click()
 check('cloud pass inherits hair form and original journey',state()['chapter']==5 and state()['stage']==3 and state()['total']==5 and len(state()['memories'])==7)
 cdp=page.context.new_cdp_session(page)
 def touch_forward(n,reverse=False):
  for kind,y in [('touchStart',270),('touchMove',316 if reverse else 224)]:
   cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':120,'y':y,'id':1}]})
  try:
   check('cloud pass floating joystick engaged',state()['input']['active'])
   advance(n * 2)  # Match the elapsed time of run(), using its finer step size.
  finally:
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 check('cloud pass budget and no grind',state()['meshes']<=700 and state()['triangles']<=50000 and state()['items']==[])
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'26-cloudpass-entry.png'))
 move(.35,3.45);run('w',18);check('real cliff blocks walking',state()['player'][2]>=3.05 and state()['sky']['blocked']>0 and not state()['sky']['gap'])
 # Real ability button plus deterministic movement, no teleport.
 page.locator('#jump').tap();advance(15);check('actual lift',state()['player'][1]>.65 and state()['sky']['ability']=='air')
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'27-cloudpass-flight.png'))
 touch_forward(10);check('crosses gap while airborne',state()['sky']['gap'] and state()['player'][2]<=1.15 and state()['sky']['history'][0]['height']>.65)
 advance(120);check('real landing and progress',state()['sky']['ability']=='ground' and abs(state()['player'][1])<.001 and state()['collected']==1)
 move(.35,-1.72);run('w',18);check('stone blocks ground movement',state()['player'][2]>=-2.15 and not state()['sky']['earth'])
 check('earth interaction ready',state()['near']=='sky:earth')
 def tap_earth():
  page.locator('#interact').tap()
  page.wait_for_function("qa.inspect().sky.ability==='earth'",timeout=3000)
 tap_earth();advance(12);check('real underground pose',state()['sky']['ability']=='earth' and state()['player'][1]<-2 and state()['sky']['trace'])
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'28-cloudpass-earth.png'))
 touch_forward(8);check('earth route real crossing',state()['sky']['earth'] and state()['player'][2]<=-3.25 and state()['sky']['history'][1]['height']<0)
 # A player may reverse after crossing. The original-side seal must still work.
 run('s',8);advance(100)
 check('earth seal available after returning to entrance side',state()['sky']['earth'] and state()['near']=='sky:earth' and state()['collected']==2)
 tap_earth();advance(12);run('w',9);advance(100)
 check('earth emerges without duplicate progress',state()['sky']['ability']=='ground' and state()['player'][1]==0 and state()['player'][2]<=-3.25 and state()['collected']==2 and len(state()['sky']['history'])==2)
 move(.35,-8.2);check('cloud gate locked until moon altar',state()['mode']=='playing' and not state()['gateReady'])
 move(.8,-6.65);advance();check('moon altar reachable',state()['near']=='sky:moon')
 page.locator('#interact').tap();page.wait_for_function("qa.inspect().sky.awakened",timeout=3000)
 check('flying form achieved',state()['stage']==4 and state()['sky']['awakened'] and state()['gateReady'] and state()['total']==5)
 advance();page.evaluate('qa.draw()');page.screenshot(path=str(root/'29-cloudpass-awakening.png'))
 move(.35,-8.2);check('fifth chapter ending',state()['mode']==('playing' if soft else 'complete') and state()['chapter']==5 and state()['stage']==4 and state()['sky']['finished'] and page.locator('#modal').is_hidden()==soft);page.evaluate('qa.draw()');page.screenshot(path=str(root/'30-world5-ending.png'));final=state()
 if soft:
  run('s',8);check('continued free movement',state()['player'][2]>final['player'][2] and state()['sky']['finished']);move(.35,-8.2);check('no repeated modal',page.locator('#modal').is_hidden() and state()['sky']['finished'])
  # The original ending remains sufficient. A voluntary reflection must not require any optional event.
  advance();base_reflection=state()
  check('base ending offers voluntary reflection without auto opening',base_reflection['near']=='sky:reflection' and base_reflection['sky']['reflection']['opens']==0 and page.locator('#modal').is_hidden())
  page.locator('#interact').tap();page.wait_for_function("qa.inspect().mode==='paused'",timeout=3000)
  base_open=state();base_record=base_open['sky']['reflection']['last']
  check('ordinary journey reflection uses only actual events',base_open['sky']['reflection']['opens']==1 and base_record['flight'] and base_record['earth'] and not base_record['resonance'] and not base_record['companion'] and not base_record['lantern'] and base_record['total']==base_open['total'] and base_record['memories']==len(base_open['memories']) and base_record['stage']==base_open['stage'])
  check('ordinary reflection text truthful and visible',page.locator('#modalTitle').inner_text()=='云门回望 · 一路有情' and page.locator('#modalBody').text_content()==base_record['body'] and '青玉灯' not in base_record['body'] and '云灵' not in base_record['body'] and page.locator('#modalGo').inner_text()=='继续云游')
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'61-reflection-base.png'))
  advance(60);base_paused=state()
  check('reflection freezes actual world without progress changes',base_paused['sky']==base_open['sky'] and base_paused['player']==base_open['player'] and all(base_paused[k]==base_reflection[k] for k in ['total','collected','memories','lore','stage','gateReady']))
  page.locator('#modalGo').tap();page.wait_for_function("qa.inspect().mode==='playing'",timeout=3000);advance()
  check('reflection returns to original journey without reset',state()['player']==base_reflection['player'] and state()['sky']['finished'] and state()['sky']['reflection']['opens']==1 and page.locator('#modal').is_hidden())
  # Post-awakening free travel: same corridor, both rock faces usable, no duplicate rewards.
  prior=state()
  move(.35,-3.7);advance();check('awakened reverse earth seal accessible',state()['near']=='sky:earth' and state()['sky']['finished'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'31-roaming-reverse-earth-ready.png'))
  tap_earth();advance(12);touch_forward(10,True)
  check('reverse earth actual crossing',state()['player'][2]>=-2.15 and state()['sky']['ability']=='earth')
  advance(100);check('reverse earth safe landing',state()['sky']['ability']=='ground' and abs(state()['player'][1])<.001 and state()['sky']['burrows']==prior['sky']['burrows']+1)
  # The original trial stays timed. Only completed play unlocks sustained flight.
  move(.35,.75);page.locator('#jump').tap();advance(15);touch_forward(5,True)
  q=state();check('free flight has no countdown',q['sky']['cruising'] and q['sky']['timer']==0 and 1.15<q['player'][2]<3.05)
  check('flight action becomes landing',page.locator('#jump').inner_text()=='落')
  page.locator('#jump').tap();check('unsafe mid-gap landing rejected',state()['sky']['deniedLandings']==q['sky']['deniedLandings']+1 and state()['sky']['landing'] is None)
  advance(320);q=state();check('hover beyond original time limit',q['sky']['cruiseAge']>8 and q['sky']['ability']=='air' and abs(q['player'][1]-1.8)<.001)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'34-free-hover.png'))
  page.locator('#menuOpen').tap();check('menu pauses hovering flight',state()['mode']=='menu')
  advance(40);s=state();check('paused flight state remains exact',s['player']==q['player'] and s['sky']['cruiseAge']==q['sky']['cruiseAge'])
  page.locator('#menuClose').tap();check('hover resumes without teleport',state()['mode']=='playing' and state()['player']==q['player'])
  touch_forward(5,True)
  check('reverse air actual crossing',state()['player'][2]>=3.05 and state()['sky']['ability']=='air')
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'32-roaming-reverse-flight.png'))
  page.locator('#jump').tap();q=state();check('safe deliberate descent starts',q['sky']['landing'] is not None and q['player'][1]>1.5)
  advance(10);s=state();check('continuous descent, no horizontal drift',0<s['player'][1]<q['player'][1] and s['player'][0]==q['player'][0] and s['player'][2]==q['player'][2])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'35-free-landing.png'))
  advance(20);check('reverse air safe landing',state()['sky']['ability']=='ground' and abs(state()['player'][1])<.001 and state()['sky']['launches']==prior['sky']['launches']+1 and state()['sky']['landings']==1)
  move(.35,3.45);page.locator('#jump').tap();advance(15);touch_forward(10);advance(30)
  page.locator('#jump').tap();advance(30)
  check('forward air remains available after awakening',state()['player'][2]<=1.15 and state()['sky']['ability']=='ground')
  # Flying cannot bypass the rock curtain even after full awakening.
  move(.35,-1.55);page.locator('#jump').tap();advance(25);n=state()['sky']['blocked'];run('w',12)
  check('sustained flight cannot bypass stone',state()['player'][2]>=-2.15 and state()['sky']['blocked']>n)
  run('s',3);page.locator('#jump').tap();advance(30)
  check('third controlled landing',state()['sky']['ability']=='ground' and state()['sky']['landings']==3)
  move(.35,-1.72);advance();check('original earth face remains accessible',state()['near']=='sky:earth')
  tap_earth();advance(12);touch_forward(8);advance(100)
  check('forward earth remains available',state()['player'][2]<=-3.25 and state()['sky']['ability']=='ground')
  move(.35,-8.2);s=state()
  check('round trip preserves completed story and progression',s['sky']['finished'] and s['sky']['awakened'] and s['stage']==4 and s['gateReady'] and s['sky']['history']==prior['sky']['history'] and all(s[k]==prior[k] for k in ['total','collected','memories','lore']) and page.locator('#modal').is_hidden())
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'33-roaming-roundtrip.png'))
  # Optional, explicitly initiated after the original story; no mandatory collectible.
  check('resonance absent until consent',state()['sky']['resonance'] is None)
  move(.8,-6.65);advance();check('post-story altar interaction',state()['near']=='sky:resonance')
  page.locator('#interact').tap();advance();q=state()['sky']['resonance'];check('optional two independent signs',q['phase']=='seeking' and q['cloudVisible'] and q['stoneVisible'] and not q['order'])
  check('resonance original budget',state()['meshes']<=700 and state()['triangles']<=50000)
  art=q['art'];visual_start=state()
  check('new art within actual prior mesh and triangle usage',visual_start['meshes']<=288 and visual_start['triangles']<=48362)
  c,g=art['cloudColor'],art['stoneColor']
  check('distinct saturated unlit seal materials',art['unlit'] and c[1]-c[0]>.5 and c[2]-c[0]>.45 and g[0]-g[2]>.5 and g[0]>g[1]>g[2])
  check('different geometric silhouettes and dormant witness',art['cloudMeshes']==2 and art['stoneMeshes']==5 and art['witnessMeshes']==2 and not art['witnessVisible'] and art['age']==0)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'36-resonance-start.png'))
  # Independent complete journeys from fresh pages. Real reverse underground travel.
  move(-.8 if order=='stone' else .35,-3.7);advance()
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'43-art-stone-near.png'))
  tap_earth();advance(12)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'40-resonance-earth-traverse.png'))
  touch_forward(10,True);advance(100)
  q=state()['sky']['resonance']
  if order=='stone':
   check('reverse stone earns only stone mark',q['stone'] and not q['cloud'] and q['order']==['stone'] and q['phase']=='seeking' and not q['stoneVisible'] and state()['player'][2]>=-2.15)
   page.evaluate('qa.draw()');page.screenshot(path=str(root/'41-resonance-stone-first.png'))
  else:
   check('wrong stone path does not award mark',not q['stone'] and state()['player'][2]>=-2.15)
  move(.8,.75);advance()
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'44-art-cloud-near.png'))
  page.locator('#jump').tap();advance(25)
  # Deliberate controlled approach using the real forward touch input.
  touch_forward(5,True);q=state();check('moving cloud crossing does not award',not q['sky']['resonance']['cloud'] and q['sky']['resonance']['hold']==0)
  advance(12);q=state();check('partial hover accumulates',0<q['sky']['resonance']['hold']<.9)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'37-resonance-cloud.png'))
  # Compare the state at confirmed menu-open with the state after 60 game steps.
  # A delayed or missing trusted tap must not be mistaken for pause advancement.
  before_pause=state()
  page.evaluate("""() => {
    window.__resonanceMenuEvents=[];
    for(const type of ['pointerdown','pointerup','pointercancel','click']){
      document.addEventListener(type,e=>{
        const b=document.getElementById('menuOpen'),hit=document.elementFromPoint(e.clientX,e.clientY);
        if(b.contains(e.target)||b.contains(hit)){
          window.__resonanceMenuEvents.push({type, trusted:e.isTrusted, pointerType:e.pointerType??null, target:e.target.id, hit:hit?.id??null, mode:qa.inspect().mode});
        }
      },true);
    }
  }""")
  page.locator('#menuOpen').tap()
  try:page.wait_for_function("qa.inspect().mode==='menu' && qa.inspect().ux.panel==='menu'",timeout=3000)
  except Exception:
   (root/'resonance-pause.json').write_text(json.dumps({'before':before_pause,'afterTap':state(),'events':page.evaluate('window.__resonanceMenuEvents')},ensure_ascii=False,indent=2));raise
  paused=state();check('resonance menu actually opened',paused['mode']=='menu' and paused['ux']['panel']=='menu' and 0<paused['sky']['resonance']['hold']<.9)
  check('menu opening does not change partial hold',paused['sky']['resonance']['hold']==before_pause['sky']['resonance']['hold'])
  advance(60);after_pause=state()
  (root/'resonance-pause.json').write_text(json.dumps({'before':before_pause,'paused':paused,'after60Steps':after_pause,'events':page.evaluate('window.__resonanceMenuEvents')},ensure_ascii=False,indent=2))
  check('paused hover preserves progress',after_pause['mode']=='menu' and after_pause['sky']['resonance']['hold']==paused['sky']['resonance']['hold'] and after_pause['player']==paused['player'] and after_pause['sky']['cruiseAge']==paused['sky']['cruiseAge'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'42-resonance-paused.png'))
  page.locator('#menuClose').tap();page.wait_for_function("qa.inspect().mode==='playing' && qa.inspect().ux.panel==='closed'",timeout=3000)
  check('resonance resume preserves partial hold',state()['sky']['resonance']['hold']==paused['sky']['resonance']['hold'])
  advance(30);q=state()['sky']['resonance']
  if order=='stone':
   check('cloud completes after stone independently',q['cloud'] and q['stone'] and q['order']==['stone','cloud'] and q['phase']=='return' and not q['cloudVisible'])
  else:
   check('cloud hover earns only cloud mark',q['cloud'] and not q['stone'] and q['order']==['cloud'] and not q['cloudVisible'])
  touch_forward(5);advance(20);page.locator('#jump').tap();advance(30)
  check('resonance safe landing',state()['sky']['ability']=='ground')
  move(-.8,-1.72);advance();tap_earth();advance(12);touch_forward(8);advance(100)
  q=state()['sky']['resonance'];check('actual marked underground passage',q['stone'] and q['cloud'] and q['order']==[order,'stone' if order=='cloud' else 'cloud'] and q['phase']=='return' and not q['stoneVisible'])
  if order=='stone':check('repeat stone traverse does not award twice',q['order']==['stone','cloud'] and q['completions']==0)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'38-resonance-return.png'))
  move(.8,-6.65);advance();check('return to real altar',state()['near']=='sky:resonance')
  check('witness not visible before actual completion',not state()['sky']['resonance']['art']['witnessVisible'])
  check('companion absent before completion',state()['sky']['companion'] is None)
  page.locator('#interact').tap();advance();q=state();check('optional resonance complete once',q['sky']['resonance']['phase']=='complete' and q['sky']['resonance']['completions']==1)
  check('actual completion lights both witness rings',q['sky']['resonance']['art']['witnessVisible'] and 0<q['sky']['resonance']['art']['age']<2.4)
  check('companion waits until witness settles',q['sky']['companion'] is None)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'45-art-witness-onset.png'))
  advance(30);pulse=state();check('witness expands through bounded motion',pulse['sky']['resonance']['art']['scale']>q['sky']['resonance']['art']['scale'] and pulse['sky']['resonance']['art']['scale']<=1.12 and pulse['player']==q['player'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'46-art-witness-pulse.png'))
  page.locator('#menuOpen').tap();page.wait_for_function("qa.inspect().mode==='menu'",timeout=3000);pstate=state();advance(60)
  check('witness motion pauses with game',state()['sky']['resonance']['art']==pstate['sky']['resonance']['art'])
  page.locator('#menuClose').tap();page.wait_for_function("qa.inspect().mode==='playing'",timeout=3000);advance(120)
  settled=state();check('witness settles with persistent mark',settled['sky']['resonance']['art']['age']==2.4 and abs(settled['sky']['resonance']['art']['scale']-1)<1e-8 and settled['sky']['resonance']['art']['witnessVisible'])
  advance(60);check('settled art stops moving',state()['sky']['resonance']['art']==settled['sky']['resonance']['art'])
  page.evaluate("document.getElementById('interact').click()");advance();s=state()
  check('no duplicate resonance or progression',s['sky']['resonance']['completions']==1 and s['sky']['history']==prior['sky']['history'] and all(s[k]==prior[k] for k in ['total','collected','memories','lore','stage','gateReady']) and s['sky']['finished'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'39-resonance-complete.png'))
  check('finished art still within previous actual budget',s['meshes']<=288 and s['triangles']<=48362)
  (root/'resonance-art.json').write_text(json.dumps({'start':visual_start,'onset':q,'pulse':pulse,'settled':settled,'end':s},ensure_ascii=False,indent=2))
  (root/'resonance-results.json').write_text(json.dumps({'completed':s['sky']['resonance'],'player':s['player'],'meshes':s['meshes'],'triangles':s['triangles'],'progress':{k:s[k] for k in ['total','collected','memories','lore','stage','gateReady']}},ensure_ascii=False,indent=2))
  # Optional companion: actual consent, ordinary movement, abilities and pause, no reward.
  q=state();pet=q['sky']['companion']
  check('one resting spirit born after completed witness',pet and pet['visible'] and not pet['following'] and pet['toggles']==0 and pet['meshes']==6)
  check('companion keeps old geometry cap',q['meshes']<=288 and q['triangles']<=48362)
  check('larger original silhouette without added mesh',pet['scale'][0]==1.30 and pet['scale'][1]==1.30 and pet['meshes']==6)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'47-companion-birth.png'))
  move(-1.12,-6.0);advance();check('resting spirit has voluntary interaction',state()['near']=='sky:companion' and '同行' in page.locator('#interact').inner_text())
  page.locator('#interact').tap();advance(12);check('trusted interaction accepts companion',state()['sky']['companion']['following'] and state()['sky']['companion']['toggles']==1)
  greet=state()['sky']['companion'];check('consent triggers one bounded greeting',greet['gesture']=='greet' and greet['gestures']==1 and greet['scale'][0]>1.30 and greet['scale'][1]<1.30)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'52-companion-greeting.png'))
  move(.35,-3.7);advance(35);q=state();pet=q['sky']['companion']
  check('greeting settles and wider side offset',pet['gesture']=='idle' and abs(pet['position'][0]-q['player'][0])>.60 and abs(pet['position'][0]-q['player'][0])<.8)
  check('companion follows on ordinary ground',pet['visible'] and math.hypot(pet['position'][0]-q['player'][0],pet['position'][2]-q['player'][2])<.9 and q['near']=='sky:earth')
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'48-companion-ground.png'))
  tap_earth();advance(12);q=state()
  check('companion waits unseen during actual underground movement',q['sky']['ability']=='earth' and q['sky']['companion']['waiting'] and not q['sky']['companion']['visible'])
  touch_forward(10,True)
  reunion=None
  for _ in range(100):
   advance();cur=state()['sky']['companion']
   if reunion is None and cur['reunions']==1:
    reunion=cur
    page.evaluate('qa.draw()');page.screenshot(path=str(root/'53-companion-reunion-onset.png'))
  q=state();pet=q['sky']['companion']
  check('actual emergence triggers single reunion gesture',reunion is not None and reunion['gesture']=='reunion' and reunion['gestures']==2 and reunion['visible'] and pet['gesture']=='idle' and pet['gestures']==2)
  check('companion reunites once after emerging',q['sky']['ability']=='ground' and pet['visible'] and not pet['waiting'] and pet['reunions']==1 and pet['hiddenFrames']>0 and math.hypot(pet['position'][0]-q['player'][0],pet['position'][2]-q['player'][2])<.9)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'49-companion-reunion.png'))
  move(.35,.75);page.locator('#jump').tap();advance(25);touch_forward(5,True);advance(45);q=state();pet=q['sky']['companion']
  check('companion hovers alongside flight',q['sky']['cruising'] and 1.15<q['player'][2]<3.05 and pet['visible'] and abs(pet['position'][1]-q['player'][1]-.65)<.08 and abs(pet['position'][2]-q['player'][2])<.12)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'50-companion-hover.png'))
  page.locator('#menuOpen').tap();page.wait_for_function("qa.inspect().mode==='menu'",timeout=3000);paused_pet=state()['sky']['companion'];advance(60)
  check('companion pauses with game',state()['sky']['companion']==paused_pet)
  page.locator('#menuClose').tap();page.wait_for_function("qa.inspect().mode==='playing'",timeout=3000)
  touch_forward(5,True);advance(15);page.locator('#jump').tap();advance(45);q=state()
  check('companion returns to safe ground after flight',q['sky']['ability']=='ground' and q['player'][2]>=3.05 and q['sky']['companion']['visible'] and abs(q['sky']['companion']['position'][1]-.65)<.08)
  move(.35,5.2);advance(40);check('companion offers voluntary rest',state()['near']=='sky:companion' and '歇息' in page.locator('#interact').inner_text())
  page.locator('#interact').tap();advance();q=state();pet=q['sky']['companion']
  check('rest consent stops following',not pet['following'] and pet['toggles']==2 and pet['visible'])
  check('rest consent triggers quiet response',pet['gesture']=='rest' and pet['gestures']==3)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'54-companion-rest-onset.png'))
  move(.35,7.0);advance(60);s=state()
  calm=s['sky']['companion'];check('rest pose settles without drifting',calm['gesture']=='idle' and calm['scale']==[1.30,1.30,1.30] and calm['gestures']==3)
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'55-companion-rest-alone.png'))
  blink_samples=[]
  for _ in range(160):
   advance();v=state()['sky']['companion'];blink_samples.append({'clock':v['clock'],'blink':v['blink'],'eyes':v['eyes'],'position':v['position']})
  check('resting eyes blink naturally and reopen',min(v['blink'] for v in blink_samples)<.30 and max(v['blink'] for v in blink_samples)==1 and all(abs(v['eyes'][0]-.068*v['blink'])<1e-8 and v['eyes'][0]==v['eyes'][1] and v['position']==calm['position'] for v in blink_samples))
  check('resting companion does not chase',s['sky']['companion']['position'][0]==pet['position'][0] and s['sky']['companion']['position'][2]==pet['position'][2])
  # Without a following spirit the shared lantern is ordinary, even at the real location.
  move(-1.32,5.8);advance(30);solo=state()
  check('solo lamp visit does not offer shared moment',solo['near']!='sky:shared-lantern' and solo['sky']['moment']['phase']=='unseen' and solo['sky']['moment']['starts']==0 and not solo['sky']['moment']['unique'])
  move(.35,5.2);advance();page.locator('#interact').tap();advance(12);s=state()
  check('companion can voluntarily rejoin without duplicates',s['sky']['companion']['following'] and s['sky']['companion']['toggles']==3 and s['sky']['companion']['meshes']==6 and s['meshes']==q['meshes'])
  check('rejoining greets once without extra meshes',s['sky']['companion']['gesture']=='greet' and s['sky']['companion']['gestures']==4 and s['meshes']==285 and s['triangles']==46776)
  check('companion never changes approved progression',s['sky']['finished'] and s['sky']['resonance']['completions']==1 and s['sky']['history']==prior['sky']['history'] and all(s[k]==prior[k] for k in ['total','collected','memories','lore','stage','gateReady']))
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'51-companion-rejoin.png'))
  (root/'companion-results.json').write_text(json.dumps({'before':q,'paused':paused_pet,'end':s},ensure_ascii=False,indent=2))
  (root/'companion-life.json').write_text(json.dumps({'greet':greet,'reunion':reunion,'rest':calm,'blink':blink_samples,'end':s['sky']['companion']},ensure_ascii=False,indent=2))
  # Shared discovery: no auto-award, actual touch consent, cancellation, pause, one stable witness.
  move(-1.32,5.8);advance(40);before_moment=state();m=before_moment['sky']['moment']
  check('shared lantern requires explicit consent',before_moment['near']=='sky:shared-lantern' and '同赏' in page.locator('#interact').inner_text() and m['phase']=='unseen' and m['hold']==0 and m['starts']==0)
  (root/'shared-lantern-baseline.json').write_text(json.dumps({'solo':solo,'before':before_moment},ensure_ascii=False,indent=2))
  check('original lamp isolation baseline',m['otherCount']==7 and m['platformOtherCount']==5 and m['gateOtherCount']==2 and m['gateParents']==['village gate','village gate'] and m['othersOriginal'] and m['matchingTassel'] and not m['unique'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'56-lantern-before.png'))
  page.evaluate("""() => {window.__sharedEvents=[];for(const type of ['pointerdown','pointerup','click'])document.addEventListener(type,e=>{if(e.target.closest?.('#interact'))window.__sharedEvents.push({type, trusted:e.isTrusted, pointerType:e.pointerType??null})},true)}""")
  page.locator('#interact').tap();advance(12);sharing=state();m=sharing['sky']['moment']
  check('trusted touch starts a partial shared moment',m['phase']=='sharing' and m['starts']==1 and 0<m['hold']<1.2 and m['unique'] and m['matchingTassel'] and m['othersOriginal'] and m['color']!=m['originalColor'])
  events=page.evaluate('window.__sharedEvents')
  check('actual trusted touch events for shared moment',any(e['type']=='pointerdown' and e['trusted'] and e['pointerType']=='touch' for e in events) and any(e['type']=='pointerup' and e['trusted'] and e['pointerType']=='touch' for e in events))
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'57-lantern-sharing.png'))
  run('d',3);advance();canceled=state();m=canceled['sky']['moment']
  check('moving freely interrupts without reward or color residue',m['phase']=='unseen' and m['hold']==0 and m['interruptions']==1 and m['completions']==0 and not m['unique'] and m['color']==m['originalColor'] and m['othersOriginal'] and canceled['player']!=sharing['player'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'58-lantern-canceled.png'))
  move(-1.32,5.8);advance(40);check('interrupted moment can be started again',state()['near']=='sky:shared-lantern')
  page.locator('#interact').tap();advance(12);m_before=state()
  page.locator('#menuOpen').tap();page.wait_for_function("qa.inspect().mode==='menu'",timeout=3000);m_paused=state();advance(60);m_after=state()
  check('shared moment and companion freeze during pause',m_before['sky']['moment']==m_paused['sky']['moment']==m_after['sky']['moment'] and m_before['sky']['companion']==m_paused['sky']['companion']==m_after['sky']['companion'] and m_before['player']==m_after['player'])
  page.locator('#menuClose').tap();page.wait_for_function("qa.inspect().mode==='playing'",timeout=3000);advance(45);done=state();m=done['sky']['moment']
  check('shared lamp completes once and changes only itself',m['phase']=='complete' and m['hold']==1.2 and m['starts']==2 and m['interruptions']==1 and m['completions']==1 and m['unique'] and m['matchingTassel'] and m['othersOriginal'] and m['color'][1]>m['color'][0]+.5)
  check('completion produces one real companion response',done['sky']['companion']['gestures']==5 and done['sky']['companion']['gesture']=='wonder' and done['player']==m_before['player'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'59-lantern-witness.png'))
  advance(80);move(.35,7.0);advance(40);move(-1.32,5.8);advance(40);end_moment=state()
  check('lamp remains stable on revisit without repeated discovery',end_moment['sky']['moment']==m and end_moment['near']!='sky:shared-lantern' and end_moment['sky']['companion']['gestures']==5)
  check('shared discovery keeps precise budget and original progress',end_moment['meshes']==285 and end_moment['triangles']==46776 and end_moment['sky']['history']==prior['sky']['history'] and end_moment['sky']['resonance']['completions']==1 and all(end_moment[k]==prior[k] for k in ['total','collected','memories','lore','stage','gateReady']))
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'60-lantern-revisit.png'))
  (root/'shared-lantern.json').write_text(json.dumps({'solo':solo,'before':before_moment,'sharing':sharing,'canceled':canceled,'pauseBefore':m_before,'paused':m_paused,'pauseAfter':m_after,'complete':done,'revisit':end_moment,'events':events},ensure_ascii=False,indent=2))
  # Revisit the original cloud gate through real flight and underground travel.
  move(.35,3.45);page.locator('#jump').tap();advance(25);touch_forward(10);advance(20)
  page.locator('#jump').tap();advance(45)
  check('return toward gate by actual safe flight',state()['sky']['ability']=='ground' and state()['player'][2]<=1.15)
  move(.35,-1.72);advance();tap_earth();advance(12);touch_forward(8);advance(100)
  move(.35,-8.2);advance();rich_before=state()
  check('optional experiences never lock the original reflection',rich_before['near']=='sky:reflection' and rich_before['sky']['reflection']['opens']==1 and rich_before['sky']['moment']==end_moment['sky']['moment'])
  page.evaluate("""() => {window.__reflectionEvents=[];for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{if(e.target.closest?.('#interact'))window.__reflectionEvents.push({type,trusted:e.isTrusted,pointerType:e.pointerType??null})},true)}""")
  page.locator('#interact').tap();page.wait_for_function("qa.inspect().mode==='paused'",timeout=3000)
  rich_open=state();record=rich_open['sky']['reflection']['last'];events_ref=page.evaluate('window.__reflectionEvents')
  check('reflection trusted touch opens one updated record',rich_open['sky']['reflection']['opens']==2 and all(any(e['type']==typ and e['trusted'] and e['pointerType']=='touch' for e in events_ref) for typ in ['pointerdown','pointerup']))
  check('reflection updates to actual resonance companion and lamp',record['resonance'] and record['companion'] and record['following'] and record['lantern'] and all(word in record['body'] for word in ['月心石','小云灵','青玉灯']) and page.locator('#modalBody').text_content()==record['body'])
  advance(60);rich_paused=state();check('rich reflection freezes all optional states',rich_paused['sky']==rich_open['sky'] and rich_paused['player']==rich_open['player'])
  page.evaluate('qa.draw()');page.screenshot(path=str(root/'62-reflection-rich.png'))
  viewport=page.viewport_size
  for w,h in [(667,375),(844,390)]:
   page.set_viewport_size({'width':w,'height':h});page.evaluate('qa.draw()')
   b=page.locator('#modalGo').bounding_box()
   check(f'{w} reflection return control fully reachable',b and b['x']>=0 and b['y']>=0 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1)
   page.screenshot(path=str(root/f'63-reflection-{w}.png'))
  page.set_viewport_size(viewport);page.locator('#modalGo').tap();advance();rich_end=state()
  check('reflection resumes same world and preserves prior progress',rich_end['mode']=='playing' and rich_end['player']==rich_before['player'] and rich_end['sky']['reflection']['opens']==2 and rich_end['sky']['moment']==rich_before['sky']['moment'] and rich_end['sky']['resonance']==rich_before['sky']['resonance'] and rich_end['meshes']==285 and rich_end['triangles']==46776 and all(rich_end[k]==prior[k] for k in ['total','collected','memories','lore','stage','gateReady']))
  (root/'journey-reflection.json').write_text(json.dumps({'baseBefore':base_reflection,'baseOpen':base_open,'basePaused':base_paused,'richBefore':rich_before,'richOpen':rich_open,'richPaused':rich_paused,'richEnd':rich_end,'events':events_ref},ensure_ascii=False,indent=2))
  page.locator('#menuOpen').click();page.locator('#advancedToggle').click();page.locator('#reset').click();page.locator('#resetConfirm').click()
 else:page.locator('#modalGo').click()
 check('replay intro',state()['mode']=='intro');page.locator('#introSkip').click();check('replay reset',state()['chapter']==1 and state()['stage']==0 and state()['total']==0 and not state()['memories'] and state()['forest'] is None and state()['temple'] is None and state()['sky'] is None and not state()['lore'] and not state()['npc']['key'] and not state()['npc']['opened'] and not state()['npc']['talks'])
 check('no page errors',not errors)
 for w,h in [(667,375),(844,390)]:
  page.set_viewport_size({'width':w,'height':h}); page.evaluate('qa.draw()'); page.screenshot(path=str(root/f'06-mobile-{w}.png'));boxes=[page.locator(x).bounding_box() for x in ['.pad','.actions','.mission','.top > div:first-child']];check(f'{w} controls inside viewport',all(b['x']>=0 and b['y']>=0 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1 for b in boxes));check(f'{w} controls not overlapping',boxes[0]['x']+boxes[0]['width']<boxes[1]['x'] and boxes[3]['x']+boxes[3]['width']<boxes[2]['x'])
 browser.close()
(root/'test-results.json').write_text(json.dumps({'checks':results,'end':final,'errors':errors,'note':'Deterministic direct step input; backend recorded in end. HTTP/injection mode recorded by harness.'},ensure_ascii=False,indent=2));print(json.dumps({'checks':results,'end':final},ensure_ascii=False,indent=2))
