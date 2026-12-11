import pathlib,json,hashlib,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
src=pathlib.Path('_frozen/R.html');s=src.read_text()
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(s)=='30c56203428fe23358d464ae8eb431e4b7c50fdc15ff5ec3f32d2e75a5118c7e'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch('</style><canvas id="view">','''#road-story{position:fixed;bottom:calc(44px + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);max-width:58%;width:max-content;text-align:center;pointer-events:none;color:#e7d6b7;background:#0c1319bd;padding:7px 13px;border-radius:5px;font-size:clamp(12px,1.8vw,16px);letter-spacing:.08em;line-height:1.5;z-index:2;text-shadow:0 1px 3px #000}#road-story[hidden]{display:none}</style><canvas id="view">''')
patch('<span id="hint">','<div id="road-story" role="status" aria-live="polite" hidden></div><span id="hint">')
patch('function tick(dt){','''const roadStory=(()=>{
 const el=document.getElementById('road-story'),seen=new Set(),history=[],queue=[];
 const lines={lamp:'灯火竟因我而灭……',shrine:'龛中烛火摇落，莫非在避我？',guest:'那道人影，怎会转瞬不见？',gate:'義莊。山路尽头，竟是此处。'};
 let active=null,remaining=0;
 function add(id){if(seen.has(id))return;seen.add(id);history.push({id,time:elapsed,x,z});queue.push(id);}
 function step(dt){const v=visitors.inspect();if(v.extinguished)add('lamp');if(v.nearShrine)add('shrine');if(v.seen&&v.vanished)add('guest');if(Math.hypot(x-gx,z-gz)<5.5&&z>=gz-5.5)add('gate');
 if(active){remaining=Math.max(0,remaining-dt);if(remaining===0)active=null;}
 if(!active&&queue.length){active=queue.shift();remaining=3.6;el.textContent=lines[active];}
 el.hidden=!active||paused;
 }
 function reset(){seen.clear();history.length=0;queue.length=0;active=null;remaining=0;el.hidden=true;el.textContent='';}
 function inspect(){return {history:history.map(e=>({...e})),queue:[...queue],active,remaining,visible:!el.hidden,text:el.textContent,gate:seen.has('gate')};}
 return {step,reset,inspect};
})();
function tick(dt){''')
patch('visitors.step(dt,elapsed);perspective.apply(hop)','visitors.step(dt,elapsed);roadStory.step(dt);perspective.apply(hop)')
patch('visitors.reset();setPause(false);tick(0)','visitors.reset();roadStory.reset();setPause(false);tick(0)')
patch('shrineResponse:()=>visitors.shrineInfo(),','shrineResponse:()=>visitors.shrineInfo(),roadStory:()=>roadStory.inspect(),')
patch('V0.16 · 荒山有异 · 古龛应魄','V0.18 · 义庄初望')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(src.read_text())
shutil.copyfile(src,E/'R.html');(E/'T.html').write_text(s)
(E/'story-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'reversible':True,'scope':'optional one-shot contextual captions from existing visitor events and gate proximity; no chapter-end claim, no geometry or movement changes'},indent=2))
