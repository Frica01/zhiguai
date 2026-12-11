import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
U=pathlib.Path('_base/U.html').read_text();s=U
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(U)=='daf953956ace726fe86fa5c820845c27106e7583a737ea6f1cce1cc680d4abb1'
P=pathlib.Path('research/v30-runtime');patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a[:100]
 s=s.replace(a,b,1);patches.append((a,b))
patch('<button id="stick-mode">摇杆：跟手</button>','<button id="stick-mode">摇杆：跟手</button><button id="quality">画质：高清优先</button><small id="offline-status" role="status" style="width:100%;font-size:12px"></small>')
patch(' function rotate(){', (P/'quality.js').read_text()+'\n function rotate(){')
patch('if(changed)engine.resize();','if(changed){engine.resize();applyQuality();}')
patch('if(!manual)tick(Math.min(.05,engine.getDeltaTime()/1000));scene.render()','if(!manual){qualityFrame(engine.getDeltaTime());tick(Math.min(.05,engine.getDeltaTime()/1000));}scene.render()')
patch('window.qa={mobile:mobileInspect,start:', 'window.qa={mobile:mobileInspect,quality:qualityInspect,qualityProbe,offline:()=>offlineState,start:')
patch("document.getElementById('loading').hidden=true;\n})();","document.getElementById('loading').hidden=true;setupOffline();\n})();")
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==U
site=E/'site/preview/night-road';site.mkdir(parents=True,exist_ok=True)
(site/'index.html').write_text(s)
sw=(P/'sw-template.js').read_text().replace('__SHA256__',sha(s))
(site/'sw.js').write_text(sw)
(E/'V.html').write_text(s)
(E/'runtime-build.json').write_text(json.dumps({'U':sha(U),'V':sha(s),'sw':sha(sw),'reversible':True,'scope':'quality policy and isolated verified shell offline; no original game changes'},indent=2))
