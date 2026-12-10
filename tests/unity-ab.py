from harness import launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
from PIL import Image
E=Path('unity-evidence');E.mkdir(exist_ok=True)
rows=[];results={}
def check(n,v):
 rows.append({'test':n,'pass':bool(v)});(E/'checks.json').write_text(json.dumps(rows,indent=2));assert v,n
with sync_playwright() as p:
 b=launch_browser(p)
 for tag,port in [('A',8766),('B',8765),('A2',8766)]:
  ctx=b.new_context(viewport={'width':1280,'height':720},has_touch=True,service_workers='block')
  pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  url='http://127.0.0.1:'+str(port)+('/zhiguai/' if port==8765 else '/')+'?qa=1'
  pg.goto(url,wait_until='load');pg.wait_for_function('window.qa');pg.evaluate('qa.stop()')
  pg.locator('#modalGo').tap();pg.wait_for_function("qa.inspect().sound.context==='running'")
  pg.evaluate('qa.step(.05)')
  pg.wait_for_function("qa.inspect().speech.active && qa.inspect().speech.id==='narration1'")
  voice=pg.evaluate('qa.inspect().speech')
  windows=[pg.evaluate('qa.speechProbe(650)') for _ in range(3)]
  pcm={'windows':windows,'speech':voice,'peak':max(w['peak'] for w in windows),'rms':max(w['rms'] for w in windows)}
  (E/(tag+'-voice.json')).write_text(json.dumps(pcm,indent=2))
  # Keep independent audio failure visible, without preventing visual capture.
  audio_ok=voice['sourceSha']=='966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc' and voice['activeNodes']==1 and pcm['rms']>.003 and pcm['peak']<.8
  rows.append({'test':tag+' exact accepted voice and PCM','pass':audio_ok})
  (E/'checks.json').write_text(json.dumps(rows,indent=2))
  pg.locator('#introSkip').click();pg.evaluate('qa.step(.05)')
  check(tag+' skip cancels speech',not pg.evaluate('qa.inspect().speech.active'))
  pg.wait_for_function("""()=>{const s=BABYLON.EngineStore.LastCreatedScene;return ['photo traced ancient tree','photo reconstructed perched crow'].every(n=>s.getMeshByName(n)?.material?.albedoTexture?.isReady())&&s.meshes.filter(m=>m.name==='haunted weathered stele').every(m=>m.material.diffuseTexture?.isReady())}""")
  if tag=='B':
   pg.wait_for_function("""()=>BABYLON.EngineStore.LastCreatedScene.getMeshByName('diorama ground').material.diffuseTexture.isReady()""")
  if tag=='B':
   pg.wait_for_function("""()=>{const s=BABYLON.EngineStore.LastCreatedScene,n=['haunted tapered branch tree','haunted weathered stele','stele pedestal','path slab','mound'];return s.meshes.filter(m=>n.includes(m.name)).every(m=>m.material.diffuseTexture?.isReady())}""")
   surfaces=pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,n=['haunted tapered branch tree','haunted weathered stele','stele pedestal','path slab','mound'];return s.meshes.filter(m=>n.includes(m.name)).map(m=>({name:m.name,faces:m.getTotalIndices()/3,vertices:m.getTotalVertices(),uv:m.getVerticesData(B.VertexBuffer.UVKind).length,finite:Array.from(m.getVerticesData(B.VertexBuffer.UVKind)).every(Number.isFinite),texture:m.material.diffuseTexture.isReady()}))}""")
   (E/'surfaces.json').write_text(json.dumps(surfaces,indent=2))
   check('53 actual surfaces textured and finite UV',len(surfaces)==53 and all(x['uv']==x['vertices']*2 and x['finite'] and x['texture'] for x in surfaces))
  state=lambda:pg.evaluate('qa.inspect()')
  capture=[]
  for label,steps in [('entrance',0),('middle',35),('north',35)]:
   if steps:pg.evaluate("(n)=>{qa.keys('w',true);for(let i=0;i<n;i++)qa.step(.05);qa.keys('w',false)}",steps)
   pg.evaluate('qa.draw()');q=state()
   check(tag+' '+label+' original geometry cap',q['webgl']>=2 and q['triangles']==49984 and q['meshes']==428 and q['moonWild']['extent']==320)
   check(tag+' '+label+' player stays valid',q['mode']=='playing' and abs(q['player'][0])<=1.66 and -8.36<=q['player'][2]<=7.25)
   if tag=='B':
    hz=q['moonWild']['horizon'];check(label+' forest actual ground contacts',hz['terrainFaces']==384 and hz['forestFaces']==384 and len(hz['roots'])==96 and all(abs(x[1]-x[3]+.025)<1e-6 for x in hz['roots']))
   # Exact active camera projection of protagonist and geometry, not hand-painted images.
   projected=pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,c=s.activeCamera,q=qa.inspect(),p=B.Vector3.Project(new B.Vector3(q.player[0],q.player[1]+.8,q.player[2]),B.Matrix.Identity(),s.getTransformMatrix(),c.viewport.toGlobal(s.getEngine().getRenderWidth(),s.getEngine().getRenderHeight()));return {x:p.x,y:p.y,z:p.z,w:s.getEngine().getRenderWidth(),h:s.getEngine().getRenderHeight()}}""")
   check(tag+' '+label+' protagonist visible on screen',.12<projected['x']/projected['w']<.88 and .15<projected['y']/projected['h']<.9 and 0<projected['z']<1)
   pg.screenshot(path=str(E/(tag+'-'+label+'.png')))
   capture.append({'label':label,'state':q,'projection':projected})
  check(tag+' original reset contract',abs(state()['camera']['beta']-1.16)<1e-8)
  check(tag+' no browser errors',not errors)
  results[tag]={'samples':capture,'pcm':pcm};(E/'comparison.json').write_text(json.dumps(results,indent=2))
  ctx.close()
 b.close()
for i in range(3):
 aa=results['A']['samples'][i]['state'];bb=results['B']['samples'][i]['state'];rr=results['A2']['samples'][i]['state']
 for k in ('player','items','total','collected','needed','chapter','stage','gateReady'):
  check('same deterministic path state '+str(i)+' '+k,aa[k]==bb[k]==rr[k])
# Images are delivered for human review. Pixel difference alone is not art improvement.
assert all(r['pass'] for r in rows),'one or more independent voice gates failed; visual evidence retained'
