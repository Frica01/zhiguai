from pathlib import Path
import json,os,threading,http.server,functools
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=Path('graphics-vii-evidence')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(E.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)+'/'
errors=[];external=[];reports={}
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME_PATH'],args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 for tag,name,tri in [('A','VI.html',27640),('B','VII.html',29488),('A2','VI.html',27640)]:
  ctx=b.new_context(viewport={'width':960,'height':540},device_scale_factor=1,reduced_motion='reduce')
  p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith(url) else None)
  p.goto(url+name);p.wait_for_function("window.hallEvidence?.report()?.engine === 'Three.js R180' && !document.querySelector('#controls').hidden",timeout=90000)
  p.evaluate('hallEvidence.view(3)');p.evaluate('hallEvidence.phase(0)');p.screenshot(path=str(E/(tag+'-altar.png')))
  reports[tag]=p.evaluate('hallEvidence.report()');assert reports[tag]['sceneTriangles']==tri and reports[tag]['lighting']['materialVariants']==5
  p.evaluate('hallEvidence.view(1)');p.evaluate('hallEvidence.phase(0)');p.screenshot(path=str(E/(tag+'-hall.png')));ctx.close()
 b.close()
assert not errors and not external
def compare(a,b):
 with Image.open(E/(a+'-altar.png')) as x,Image.open(E/(b+'-altar.png')) as y:
  d=ImageChops.difference(x.convert('RGB').crop((320,280,640,410)),y.convert('RGB').crop((320,280,640,410)))
  return sum(max(v)>3 for v in d.getdata())
change=compare('A','B');restore=compare('A','A2')
assert change>100 and restore==0,(change,restore)
assert reports['B']['render']['drawCalls']<=reports['A']['render']['drawCalls']+1
(E/'browser-report.json').write_text(json.dumps({'reports':reports,'changed_pixels':change,'restored_pixels':restore,'errors':errors,'external':external,'pass':True,'note':'software WebGL; artistic review separate'},indent=2))
server.shutdown()
