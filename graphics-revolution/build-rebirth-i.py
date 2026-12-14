from pathlib import Path
import sys,re,json,hashlib,base64,gzip,io,subprocess,tempfile,struct
from PIL import Image
sha=lambda b:hashlib.sha256(b).hexdigest()
b64=lambda b:base64.b64encode(b).decode()
viii=Path(sys.argv[1]).read_bytes();old=Path(sys.argv[2]).read_bytes();legacy=Path(sys.argv[3]).read_bytes()
assert sha(viii)=='d0e76a1dc7f863cb1aabd46034dab9909e2c861ad83dcfc84e084a4805976d43'
assert sha(old)=='3f9f177af7caf51f1d0e6987885adeb7e182334ae64741e0ba99eff68f875292'
assert sha(legacy)=='cf389326a994e28942211b3e61056c090e0855876cdc77bf8b65639b562a85ee'
data=json.loads(re.search(rb'const l2data=(\{.*?\});',old,re.S)[1]);raw={k:base64.b64decode(v,validate=True) for k,v in data.items()}
expected={'p':'70d68128f2e54c940565dfd490c7558a3a2583a763f1b815c74d2d41f8656518','n':'c788fef672a349d2a98edbfee56532ac95fe02142db1db376b49ee79b837ec0a','uv':'7be2ad55320c2fb11d43e3f2ad0737420581042eff40f9793cb9c140fec319aa','i':'02d40bd5152da32d7b576e0093eb630225f31debb532714bc36d94ece18dc331','texture':'56a1819906e1b98658036447421a823e0a2ab1c2692ab53bf4f8d7b7fb6a5115'}
assert {k:sha(v) for k,v in raw.items()}==expected
assert len(raw['p'])==len(raw['n'])==9649*12 and len(raw['uv'])==9649*8 and len(raw['i'])==16000*12
assert max(struct.unpack('<48000I',raw['i']))<9649
im=Image.open(io.BytesIO(raw['texture'])).convert('RGB');assert im.size==(2048,1024)
out=io.BytesIO();im.save(out,format='JPEG',quality=86,subsampling=0,optimize=True);texture=out.getvalue()
score=base64.b64decode(re.search(rb"const scoreBytes='([^']+)'",legacy)[1],validate=True)
assert sha(score)=='5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953'
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'score.wav';p.write_bytes(score);q=Path(d)/'score.ogg'
 subprocess.run(['ffmpeg','-v','error','-i',str(p),'-map_metadata','-1','-c:a','libopus','-b:a','32k','-vbr','on','-application','audio',str(q)],check=True)
 music=q.read_bytes()
# Preserve float32/uint32 bytes, compress losslessly; texture/music derivatives are explicitly lossy.
assets={'geometry':{k:b64(gzip.compress(raw[k],mtime=0)) for k in ['p','n','uv','i']},'texture':'data:image/jpeg;base64,'+b64(texture),'music':'data:audio/ogg;base64,'+b64(music)}
oldtxt=legacy.decode();gait=re.search(r'const gait=\(\(\)=>\{.*?\}\)\(\);',oldtxt,re.S)[0]
assert 'period=1/2.6,contact=.16,peak=.16,speed=3.6' in gait
story={k:re.search(r"\b"+k+r":\{speaker:'([^']+)',text:'([^']+)',duration:([\d.]+)\}",oldtxt).groups() for k in ['white','home']}
assert story['white'][1]=='白白的灯……像是给我留的。' and story['home'][1]=='这里真安静，倒像是能安心睡一觉的地方。'
s=viii.decode();orig=s
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep('万籁有灵 · Three.js R180','由境入戏 · Three.js R180')
rep('华夏志怪 · 万籁有灵</h1>','华夏志怪 · 由境入戏</h1>')
rep('GRAPHICS REVOLUTION VIII<br>香烟 · 风声 · 灯影','THREE REBIRTH I<br>义庄 · 可玩切片')
rep('</style></head>', '''#quick{max-width:77vw}#quick button{min-height:36px}#quick [data-quick-view]{display:none}.nav{display:none!important}#stick{position:absolute;bottom:max(16px,env(safe-area-inset-bottom));left:max(16px,env(safe-area-inset-left));width:104px;height:104px;border:1px solid #d6b28a55;border-radius:50%;background:#171e2880;touch-action:none;z-index:5}#stick i{position:absolute;left:34px;top:34px;width:36px;height:36px;border:1px solid #d6b28a99;border-radius:50%;background:#a58b6c66;pointer-events:none}#stick[hidden],#gameplay[hidden]{display:none}#gameplay{position:absolute;bottom:max(16px,env(safe-area-inset-bottom));right:max(16px,env(safe-area-inset-right));z-index:5;display:flex;gap:8px}#gameplay button{min-height:44px;min-width:64px}#storyline{position:absolute;bottom:16%;left:50%;transform:translateX(-50%);max-width:min(70vw,620px);text-align:center;padding:8px 14px;background:#10151bc9;border-radius:6px;color:#f3e0bf;pointer-events:none;z-index:4;font-size:15px}#storyline:empty{display:none}#nearHint{position:absolute;bottom:7%;left:50%;transform:translateX(-50%);font-size:11px;color:#e1c8a6;pointer-events:none;max-width:52vw;text-align:center}@media(orientation:portrait){#quick{max-width:74vw}#storyline{bottom:22%}}@media(max-height:460px){#stick{width:88px;height:88px}#stick i{left:28px;top:28px;width:32px;height:32px}#storyline{font-size:13px;bottom:17%}}
</style></head>''')
rep('<button id="panelToggle" aria-expanded="false">调试</button>','<button id="perspective" aria-pressed="true">第三人称</button><button id="full">全屏</button><button id="panelToggle" aria-expanded="false">调试</button>')
rep('<script>window.bootStart=','<div id="stick" hidden aria-label="移动摇杆"><i></i></div><div id="gameplay" hidden><button id="interact" disabled>查看</button><button id="restart">归位</button></div><div id="storyline" role="status"></div><div id="nearHint"></div><script>window.bootStart=')
# Preserve entire original engine and shared Hall scripts. Add only Three renderer adapter hook.
rep("return{engine:'Three.js R'+T.REVISION,setView", "let hero=null;return{engine:'Three.js R'+T.REVISION,async installHero(){hero=await RebirthHero(T,scene);},heroPose(q){hero?.pose(q);},heroInfo(){return hero?.info()??null;},setView")
rep('function view(){let c=Math.cos(pitch),t=[p[0]+Math.sin(yaw)*c,p[1]+Math.sin(pitch),p[2]+Math.cos(yaw)*c];R.setView(p,t);}', 'function view(){gameView();}')
rep('function setView(i){const q=H.fixed[i];p=q.p.slice();let d=q.t.map((v,k)=>v-p[k]);yaw=Math.atan2(d[0],d[2]);pitch=Math.atan2(d[1],Math.hypot(d[0],d[2]));samples=[];freezeUntil=performance.now()+900;}','function setView(i){resetPlayer(i);samples=[];freezeUntil=performance.now()+900;}')
start=s.index('if(!measure){let x=(keys.has');end=s.index('else if(measure.sweep)',start)
s=s[:start]+'if(!measure){playerStep(sec);}'+s[end:]
rep("setView(0);resize();view();await R.prewarm();","await R.installHero();setView(0);resize();view();await R.prewarm();")
rep("$('#quick').hidden=false;window.addEventListener","$('#quick').hidden=false;$('#stick').hidden=false;$('#gameplay').hidden=false;window.addEventListener")
rep("$('#audioToggle').onclick=async()=>{const on=await audio.toggle();","$('#audioToggle').onclick=async()=>{const desire=!audio.info().wanted;musicToggle(desire);const on=await audio.toggle();if(!on)musicToggle(false);")
rep("audio:audio.info()};}","audio:audio.info(),rebirth:playerInfo()};}")
rep('no gameplay or audio in this micro scene.','no full chapter.') if 'no gameplay or audio in this micro scene.' in s else None
rep("static lantern shadow approximation; micro scene, not full game.","static lantern shadow approximation; playable hall slice, not full chapter.")
rep("window.addEventListener('blur',()=>{keys.clear();","window.addEventListener('blur',()=>{keys.clear();releaseStick();")
rep("window.hallEvidence={report:", "window.hallEvidence={report:")
# module lives inside existing application closure; legacy gait source used byte-for-byte.
runtime=Path('graphics-revolution/rebirth-runtime.js').read_text().replace('/*LEGACY_GAIT*/',gait).replace('/*LEGACY_STORY*/',json.dumps(story,ensure_ascii=False))
rep('function view(){gameView();}',runtime+'\nfunction view(){gameView();}')
hero=Path('graphics-revolution/rebirth-hero.js').read_text()
rep('<script>/* Renderer adapters for identical scene data; no reference game application code. */','<script>window.RebirthAssets='+json.dumps(assets,separators=(',',':'))+';\n'+hero+'</script>\n<script>/* Renderer adapters for identical scene data; no reference game application code. */')
out=Path(sys.argv[4]);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(s.encode())
a,b=[re.findall(r'<script>(.*?)</script>',q,re.S) for q in (orig,s)]
assert len(a)==6 and len(b)==7 and a[1]==b[1] and a[2]==b[2]
for j,x in enumerate(b):
 p=out.parent/f'.check-{j}.js';p.write_text(x);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
report={'base_sha256':sha(viii),'legacy_baseline_sha256':sha(old),'legacy_story_sha256':sha(legacy),'output_sha256':sha(out.read_bytes()),'bytes':out.stat().st_size,'scene_triangles':29488,'scene_batches':22,'hero_triangles':16000,'hero_vertices':9649,'source_asset_hashes':expected,'texture_derivative_sha256':sha(texture),'texture_resolution':[2048,1024],'texture_bytes':len(texture),'music_source_sha256':sha(score),'music_ogg_sha256':sha(music),'music_bytes':len(music),'legacy_gait_sha256':sha(gait.encode()),'legacy_story_lines':story,'voice':'no matched recorded dialogue recovered; subtitles only','first_person':'avatar hidden; original first-person hand rig not yet ported'}
(out.parent/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
assert report['bytes']<2000000,report['bytes']
