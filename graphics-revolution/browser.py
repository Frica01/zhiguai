import json,pathlib,subprocess,threading,http.server,functools,os,hashlib
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('preview-evidence');root=pathlib.Path('_site').resolve()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)+'/preview/graphics/'
errors=[];external=[];report={}
def gate(p,version):
 p.wait_for_function("window.hallEvidence?.report()?.engine === 'Three.js R180' && !document.querySelector('#controls').hidden",timeout=90000)
 data=p.evaluate('hallEvidence.report()');assert data['sceneTriangles']==27640 and data['lighting']['version']==version,data
 return data
def snap(p,name):
 p.evaluate('hallEvidence.phase(0)');p.screenshot(path=str(E/(name+'.png')))
def diff(a,b):
 with Image.open(E/(a+'.png')) as x,Image.open(E/(b+'.png')) as y:
  # Exclude HUD/control overlays, compare central scene only.
  d=ImageChops.difference(x.convert('RGB').crop((0,120,960,410)),y.convert('RGB').crop((0,120,960,410)))
  return sum(1 for v in d.getdata() if max(v)>3)
with sync_playwright() as w:
 browser=w.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or '/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 ctx=browser.new_context(viewport={'width':960,'height':540},device_scale_factor=1)
 p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith('http://127.0.0.1:') else None)
 p.goto(base+'v.html');report['v']=gate(p,'V');p.evaluate('hallEvidence.view(3)')
 p.locator('#living').click();a=p.evaluate('hallEvidence.phase(0)');snap(p,'IV-altar')
 p.locator('#living').click();samples=p.evaluate('[0,.25,.5,1,2].map(t=>hallEvidence.phase(t))')
 assert len({x['candleIntensity'] for x in samples})>1
 p.locator('#living').click();a2=p.evaluate('hallEvidence.phase(0)');assert a==a2
 p.locator('#living').click();p.emulate_media(reduced_motion='reduce');reduced=p.evaluate('[0,.5,1].map(t=>hallEvidence.phase(t))');assert reduced[0]==reduced[1]==reduced[2]
 report['v_phases']=samples;report['v_iv_return']=a==a2;report['reduced_motion']=reduced
 p.goto(base);report['vi']=gate(p,'VI')
 active=p.evaluate("Array.from(new Set(Hall.batches.map(b=>b.mat))).filter(id=>['lacquer','wood','darkwood','brick','paper','lantern'].includes(id)).sort()")
 assert active==['brick','darkwood','lacquer','lantern','wood'],active
 assert report['vi']['lighting']['materialVariants']==len(active),report['vi']['lighting']
 report['active_materials']=active
 (E/'graphics-initial.json').write_text(json.dumps(report,indent=2))
 # Disable living flicker and use fixed view so comparisons isolate materials.
 p.locator('#living').click()
 results=[]
 for i in range(4):
  p.evaluate('(i)=>hallEvidence.view(i)',i)
  p.locator('#materialVI').click();snap(p,f'view{i}-A')
  a=p.evaluate('hallEvidence.report()')
  p.locator('#materialVI').click();snap(p,f'view{i}-B')
  b=p.evaluate('hallEvidence.report()')
  p.locator('#materialVI').click();snap(p,f'view{i}-A2')
  a2=p.evaluate('hallEvidence.report()')
  assert a['lighting']['version']=='IV' and b['lighting']['version']=='VI' and a2['lighting']==a['lighting']
  assert a['sceneTriangles']==b['sceneTriangles']==a2['sceneTriangles']==27640
  assert a['render']['drawCalls']==b['render']['drawCalls']==a2['render']['drawCalls']
  change=diff(f'view{i}-A',f'view{i}-B');restore=diff(f'view{i}-A',f'view{i}-A2')
  results.append({'view':i,'changed_pixels_gt3':change,'restore_pixels_gt3':restore,'calls':b['render']['drawCalls']})
  assert restore==0,(i,restore)
  p.locator('#materialVI').click()
 assert sum(x['changed_pixels_gt3'] for x in results)>1000,results
 report['ab']=results
 p.set_viewport_size({'width':844,'height':390});p.wait_for_timeout(500);p.evaluate('hallEvidence.view(1)');snapname=E/'mobile-landscape.png';p.screenshot(path=str(snapname))
 report['mobile']=p.evaluate('hallEvidence.report()')
 assert report['mobile']['viewport']==[844,390]
 # New context offline after navigation would require service worker: this is self-contained, test with HTTP only allowed once.
 assert not errors and not external,(errors,external)
 report.update(errors=errors,external_requests=external,pass_=True,note='CI software WebGL only, not physical GPU or artistic approval')
 (E/'graphics-browser.json').write_text(json.dumps(report,indent=2))
 browser.close()
server.shutdown()
