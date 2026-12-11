import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
M=pathlib.Path('_base/M.html').read_text();s=M
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(M)=='7f7c52017987bb64218f55cb680e5491c21ac427ad57b8421ad81c7717b4e82d'
P=pathlib.Path('research/v30-mobile');patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a[:120]
 s=s.replace(a,b,1);patches.append((a,b))
css=(P/'mobile.css').read_text()
patch('</style><canvas id="view">','\n'+css+'</style><div id="mobile-stage"><canvas id="view">')
patch('<button id="full">全屏</button>','<button id="direction" hidden>横屏</button><button id="reset-view">复位</button><button id="full">全屏</button>')
patch('<button id="start">睁开眼睛</button>','<button id="start">睁开眼睛</button><button id="start-immersive" hidden>横屏沉浸</button>')
patch('<button id="steady">稳镜：关</button>','<button id="steady">稳镜：关</button><button id="stick-mode">摇杆：跟手</button>')
patch('V0.25 · 黑棺惊羽','第一章 · 夜有归处')
# Move the existing attribution into the logical stage, without changing its text.
a=s.rfind('<div style="position:absolute;bottom:4px;left:4px;')
b=s.index('</div>',a)+6
credit=s[a:b];assert 'Crow recording:' in credit
patch(credit,'')
patch('</section></div><script>function _Babylon','</section></div><div id="mobile-toast" hidden role="status"></div>'+credit+'</div><script>function _Babylon')
a=s.index("document.getElementById('full').onclick=async()=>{",s.rfind('<script>'))
b=s.index('cam.position=V(x,height(x,z)+1.66,z);let manual=false;',a)
old=s[a:b];new=(P/'mobile.js').read_text();patch(old,new)
patch("keys.clear();joy={x:0,y:0};knob.style.transform='translate(-50%,-50%)';if(audio)","releaseInputs();if(audio)")
patch('x=path(0);z=0;yaw=0;pitch=0;phase=0;','x=path(0);z=0;yaw=0;pitch=0;cam.fov=.95;phase=0;')
patch('window.qa={start:','window.qa={mobile:mobileInspect,start:')
rev=s
for a,b in reversed(patches):
 if b:
  assert rev.count(b)==1,b[:100];rev=rev.replace(b,a,1)
 else:
  # Attribution was immediately before the closing html tag.
  assert rev.count('</html>')==1;rev=rev.replace('</html>',a+'</html>',1)
assert rev==M
(E/'M.html').write_text(M);(E/'T.html').write_text(s)
(E/'mobile-build.json').write_text(json.dumps({'M':sha(M),'T':sha(s),'reversible':True,'source':'Frica01/celestia@3bbeac985190e047b47970d725316b35a160af4a/mobile.js: stageMode/stagePoint; adapted lifecycle and input ownership','scope':'stage orientation, native fullscreen fallback, floating/fixed stick, look+bounded FOV pinch, release on lifecycle; original game logic unchanged'},indent=2))
