from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
E=Path('haunted-integration-evidence');rows=[]
def check(n,v):
 rows.append({'name':n,'pass':bool(v)});(E/'visual-checks.json').write_text(json.dumps(rows,indent=2));assert v,n
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':1280,'height':720},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()');pg.locator('#modalGo').click();pg.evaluate('for(let i=0;i<130;i++)qa.step(.05)')
 state=lambda:pg.evaluate('qa.inspect()')
 s=state();check('actual WebGL2',s['webgl']>=2);check('actual complete scene budget',s['triangles']<=50000 and s['meshes']<=700 and s['moonWild']['extent']==320)
 pg.wait_for_function("""()=>{const s=BABYLON.EngineStore.LastCreatedScene;return ['photo traced ancient tree','photo reconstructed perched crow'].every(n=>s.getMeshByName(n)?.material?.albedoTexture?.isReady())&&s.meshes.filter(m=>m.name==='haunted weathered stele').every(m=>m.material.diffuseTexture?.isReady())}""",timeout=15000)
 info=pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,get=n=>{const m=s.getMeshByName(n);m.computeWorldMatrix(true);const b=m.getBoundingInfo().boundingBox;return {triangles:m.getTotalIndices()/3,min:b.minimum.asArray(),max:b.maximum.asArray(),worldMin:b.minimumWorld.asArray(),worldMax:b.maximumWorld.asArray(),parent:m.parent.name,ready:m.material.albedoTexture.isReady(),uv:m.getVerticesData(B.VertexBuffer.UVKind).length}};return {tree:get('photo traced ancient tree'),crow:get('photo reconstructed perched crow'),stones:s.meshes.filter(m=>m.name==='haunted weathered stele').map(m=>({ready:m.material.diffuseTexture.isReady(),uv:m.getVerticesData(B.VertexBuffer.UVKind).length}))}}""")
 check('actual static triangles and all stone textures',info['tree']['triangles']==148 and info['crow']['triangles']==400 and len(info['stones'])==9 and all(x['ready'] and x['uv']>0 for x in info['stones']))
 check('ground and branch parent',abs(info['tree']['min'][1])<.0001 and abs(info['crow']['min'][1])<.0001 and info['crow']['parent']=='haunted perched crow 0')
 contact=json.loads((E/'branch-contact.json').read_text())
 actual=pg.evaluate("""()=>{const s=BABYLON.EngineStore.LastCreatedScene,m=s.getMeshByName('photo reconstructed perched crow');return m.parent.position.asArray()}""")
 check('actual branch surface pivot gap',abs(actual[0]-contact['surface_xz'][0])<.0001 and abs(actual[2]-contact['surface_xz'][1])<.0001 and abs(actual[1]-contact['root_y'])<.0001 and .003<contact['pivot_gap']<.005)
 pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'01-default.png'))
 # Audit-only camera, restore before simulation. No game source or gameplay changes.
 pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,c=s.activeCamera,m=s.getMeshByName('photo traced ancient tree');window.__cam={target:c.target.clone(),alpha:c.alpha,beta:c.beta,radius:c.radius,limit:c.lowerRadiusLimit};c.lowerRadiusLimit=1.3;c.setTarget(m.getAbsolutePosition().add(new B.Vector3(0,2.2,0)));c.alpha=2.3;c.beta=1.35;c.radius=7;}""");pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'02-tree.png'))
 pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,c=s.activeCamera,m=s.getMeshByName('photo reconstructed perched crow');c.setTarget(m.getAbsolutePosition().add(new B.Vector3(0,.19,0)));c.alpha=2.3;c.beta=1.4;c.radius=1.6;}""");pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'03-crow.png'))
 pg.evaluate("""()=>{const B=BABYLON,s=B.EngineStore.LastCreatedScene,c=s.activeCamera,m=s.getMeshByName('haunted weathered stele');c.setTarget(m.getAbsolutePosition().add(new B.Vector3(0,.65,.59)));c.alpha=1.6;c.beta=1.4;c.radius=2.5;}""");pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'04-stone.png'))
 pg.evaluate("""()=>{const c=BABYLON.EngineStore.LastCreatedScene.activeCamera,k=window.__cam;c.setTarget(k.target);c.alpha=k.alpha;c.beta=k.beta;c.radius=k.radius;c.lowerRadiusLimit=k.limit;}""")
 # Observe expanded scenery through real camera input; no default camera change.
 pg.mouse.move(640,360);pg.mouse.down();pg.mouse.move(640,260,steps=8);pg.mouse.up();pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'07-lower-angle.png'));pg.locator('#viewReset').click()
 pg.evaluate('for(let i=0;i<110;i++)qa.step(.05)');g=state();check('gust hides perched birds',g['moonWild']['active'] and not any(x['enabled'] for x in g['moonWild']['dress']['perched']));pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'05-gust.png'))
 pg.evaluate('for(let i=0;i<150;i++)qa.step(.05)');r=state();check('perched returns and budget invariant',not r['moonWild']['active'] and all(x['enabled'] for x in r['moonWild']['dress']['perched']) and r['triangles']==s['triangles']);pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'06-return.png'))
 (E/'scene.json').write_text(json.dumps({'start':s,'gust':g,'return':r,'geometry':info,'errors':errors},indent=2));check('no browser errors',not errors);b.close()
