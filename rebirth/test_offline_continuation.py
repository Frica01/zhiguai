"""Exact-byte isolated offline continuation for 480e287: preserve 67 verified assertions."""
from pathlib import Path
import json,hashlib,traceback
from playwright.sync_api import sync_playwright
root=Path('rebirth-evidence');root.mkdir(exist_ok=True)
html=Path('REBIRTH-I-PLAYABLE.html').resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'html':'631251bc02ba88b9d39803efe6c25350c6bb2fa988aef6a3d897659117113b64','js':'c8b35986bb2ef95577fc737f090cd8007c8a361dc58f82aeaf99a66a884d3ccd','engine':'d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c'}
actual={'html':sha(html),'js':sha(Path('rebirth-dist/village.js')),'engine':sha(Path('rebirth-dist/assets/babylon.js'))}
receipt={'prior_head':'480e287100aabcc97852683a1fa4c89b41dd2536','prior_run':48275261045,'prior_attempt':2,'prior_artifact':16268254673,'prior_artifact_sha256':'f67a498b726276c2545fbbc71fa7c942b0cc168f005c8ee764ff5c844497969b','expected':expected,'actual':actual,'checks':[],'errors':[],'requests':[],'console':[]}
def save(): (root/'offline-continuation.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
def check(name,value):
 receipt['checks'].append({'name':name,'pass':bool(value)});save();assert value,name
check('exact same runtime HTML JS engine bytes',actual==expected)
expected_folk=[{'id':'guardian-a','source':'f3896d64a8d9f6989564797f330cafbb28f8d40d0bd64cd8789421e0c34eab39','doorHash':'a2558b6e','eyeHash':'00e413be','reliefHash':'469d0683','width':512,'height':960},{'id':'guardian-b','source':'0e254c8ca60632d1f9cbeab8ee2b04738003a4ddb9b5ea41eef3673c19f7c206','doorHash':'b5819396','eyeHash':'c400678a','reliefHash':'c6620c84','width':512,'height':960}]
with sync_playwright() as p:
 # Independent process; no previous scene or renderer resident. Keep original 15s QA timeout.
 browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 ctx=browser.new_context(viewport={'width':844,'height':390},offline=True)
 ctx.add_init_script("""window.__offlineErrors=[];addEventListener('unhandledrejection',e=>window.__offlineErrors.push(String(e.reason?.stack||e.reason)));addEventListener('error',e=>window.__offlineErrors.push(String(e.error?.stack||e.message||e.target?.src||'resource error')),true);""")
 page=ctx.new_page()
 def onerror(e):receipt['errors'].append(str(e));save()
 def onrequest(r):receipt['requests'].append({'url':r.url[:200],'type':r.resource_type})
 page.on('pageerror',onerror)
 page.on('request',onrequest)
 page.on('requestfailed',lambda r:receipt['errors'].append('requestfailed '+r.url[:160]+': '+str(r.failure)))
 page.on('console',lambda m:receipt['console'].append({'type':m.type,'text':m.text[:500]}))
 try:
  page.goto(html.as_uri()+'?qa=1',wait_until='load')
  page.wait_for_function('!!window.__rebirth',timeout=15000)
  page.evaluate('__rebirth.advance(2)')
  local=page.evaluate('__rebirth.inspect()');folk=page.evaluate('__rebirth.folkInspect()')
  receipt.update({'state':local,'folk':folk,'init_errors':page.evaluate('window.__offlineErrors')})
  page.screenshot(path=str(root/'09-standalone-offline.png'))
  check('standalone offline real WebGL starts same scene',local['mesh']==333 and local['triangles']==85412 and local['engine']['renderer'] and not receipt['errors'] and not receipt['init_errors'])
  check('standalone historical texture bytes match split runtime',folk==expected_folk)
  check('no HTTP requests during offline file launch',not any(q['url'].startswith(('http://','https://')) for q in receipt['requests']))
 except Exception as e:
  receipt['exception']=traceback.format_exc()
  try:receipt['startup']=page.evaluate("""()=>({ready:document.readyState,engine:typeof BABYLON,art:typeof FOLK_ART,qa:!!window.__rebirth,initErrors:window.__offlineErrors,online:navigator.onLine})""")
  except Exception as diag:receipt['diagnostic_error']=str(diag)
  try:page.screenshot(path=str(root/'offline-failed.png'),timeout=5000)
  except Exception:pass
  save();raise
 finally:
  save();browser.close()
