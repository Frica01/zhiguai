"""RETURN XIII: story, optional roadside inspections, and a readable journal.
Patch only the controller and minimal HTML UI; preserve all embedded scene/audio/engine payloads.
"""
import pathlib,hashlib,json,re,gzip,base64,subprocess
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
raw=(R/'_xii_original/index.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==18610777 and sha(raw)=='0e6a7e7fba0c38f483a39a08f3a60087603bb91e4a5260677676235231e5aae9'
s=raw.decode(); m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
g=gzip.decompress(base64.b64decode(m[4][2])).decode()
changes=[]
def rep(a,b):
 global g
 assert g.count(a)==1,(a[:100],g.count(a))
 g=g.replace(a,b);changes.append(a[:100])
rep('function showLine(id,speaker,text,seconds){if(seenStory.has(id))return;seenStory.add(id);storyHistory.push({id,speaker,text});$(\'#storyline\').textContent=speaker+\' · \'+text;storyUntil=performance.now()+seconds*1000;}',"""
// Simulation clock, not wall clock: captions do not silently expire in a hidden tab or while reading.
let storyClock=0,storyActive=null,storyQueue=[],storyDisplayed=new Set(),roadFindings=new Set();
function storyPump(){
 if(storyActive&&storyClock<storyUntil)return;
 storyActive=storyQueue.shift()||null;
 if(storyActive){storyDisplayed.add(storyActive.id);storyUntil=storyClock+storyActive.seconds*1000;$('#storyline').textContent=storyActive.speaker+' · '+storyActive.text;}
 else {storyUntil=storyClock;$('#storyline').textContent='';}
}
function showLine(id,speaker,text,seconds,manual=false){
 const wasSeen=seenStory.has(id);
 if(wasSeen&&!manual)return;
 if(!wasSeen){seenStory.add(id);storyHistory.push({id,speaker,text});}
 if(storyActive?.id===id||storyQueue.some(q=>q.id===id))return;
 const line={id,speaker,text,seconds};
 if(manual&&storyActive){
  const remaining=(storyUntil-storyClock)/1000;
  if(remaining>0)storyQueue.unshift({...storyActive,seconds:Math.max(1.2,remaining)});
  storyActive=null;storyQueue.unshift(line);
 }else if(manual)storyQueue.unshift(line);
 else storyQueue.push(line);
 storyPump();
}
function roadTarget(){
 let result=null,best=2.65;
 for(const [kind,pos] of [['lamp',returnRoad.lamp],['shrine',returnRoad.shrine]]){
  const d=Math.hypot(x-pos[0],z-pos[2]);if(d<best){best=d;result={kind,x:pos[0],z:pos[2]};}
 }
 return result;
}
function renderJournal(){
 const list=$('#journalEntries');list.replaceChildren();
 if(!storyHistory.length){const p=document.createElement('p');p.textContent='沿山路走走，见闻会记在这里。';list.append(p);}
 for(const item of storyHistory){const p=document.createElement('p'),speaker=document.createElement('strong');speaker.textContent=item.speaker+' · ';p.append(speaker,document.createTextNode(item.text));list.append(p);}
}
function journalOpen(on){$('#journal').hidden=!on;$('#journalToggle').setAttribute('aria-expanded',String(on));keys.clear();releaseStick();if(on){renderJournal();$('#journalClose').focus();}else $('#journalToggle').focus();}
function storyState(){return{clock:storyClock,active:storyActive?.id??null,queued:storyQueue.map(q=>q.id),displayed:[...storyDisplayed],findings:[...roadFindings],journalOpen:!$('#journal').hidden};}
""")
rep("if(z< -9){interactionTarget=null;$('#interact').disabled=true;$('#nearHint').textContent='';const ev=","""storyPump();if(z< -9){interactionTarget=roadTarget();$('#interact').disabled=!interactionTarget;$('#nearHint').textContent=interactionTarget?(interactionTarget.kind==='lamp'?'路灯 · 查看':'古龛 · 查看'):'';const ev=""")
rep("if(performance.now()>storyUntil)$('#storyline').textContent='';goal();return;","storyPump();goal();return;")
rep("if(!roadJourney.entered){roadJourney.entered=true;roadJourney.events.push('entered');}","""if(!roadJourney.entered){roadJourney.entered=true;roadJourney.events.push('entered');showLine('road-entered','小僵尸',roadFindings.has('shrine')?'龛前那点香火引我到了这里。有人在这儿等我么？':'一路灯火，终于有个能避风的地方了。',4);}""")
rep("goal();if(performance.now()>storyUntil&&$('#storyline').textContent)$('#storyline').textContent='';","goal();storyPump();")
rep("&&!seenStory.has('home')&&performance.now()>storyUntil","&&!seenStory.has('home')")
rep("月冷山深……远处，好像有灯。","月亮还在。我怎么会一个人在这山里……远处，好像有灯。")
rep("灯火竟因我而灭……","灯火忽暗了。莫不是我吓着它了？我只是想借一点光。")
rep("龛中烛火摇落，莫非在避我？","龛前的香火还没散尽。有人来过这条山路。")
rep("那道人影，怎会转瞬不见？","刚才似乎有人站在那里。怎么一眨眼，便只剩下风了？")
rep("義莊。山路尽头，竟是此处。","義莊……这里的灯倒是亮着。进去看看罢。")
rep("夜有归处。天还没亮，我再去寻一寻自己的来历。","那残簿上的无名客，会是我吗？这地方虽冷，却让我想起了家。天未亮，且再寻寻来路。")
rep("!roadJourney.events.includes(\"shrine\")?\"循山路前行 · 探看古龛\":\"沿灯火前行 · 山路尽头是义庄\"","!roadJourney.events.includes(\"shrine\")?\"循山路前行 · 古龛可查看\":roadFindings.has('shrine')?\"循灯入庄 · 记下古龛见闻\":\"沿灯火前行 · 古龛可选查看\"")
rep("function playerStep(dt){let f=","function playerStep(dt){if(!$('#journal').hidden){keys.clear();releaseStick();return;}if(!document.hidden)storyClock+=Math.max(0,dt)*1000;let f=")
# Keep the existing two clue orders and completion state; optional road readings are never mandatory.
a=g.index("$('#interact').onclick=()=>")
b=g.index("\n$('#restart').onclick=",a)
old=g[a:b]
rep(old,"""$('#interact').onclick=()=>{
 if(!interactionTarget||!$('#journal').hidden)return;
 const target=interactionTarget;interactions.push({...target});
 if(target.kind==='lamp'||target.kind==='shrine'){
  roadFindings.add(target.kind);
  if(target.kind==='lamp')showLine('inspect-lamp','小僵尸','灯是给夜行人照路的吧？那我便沿着它走。',3.8,true);
  else showLine('inspect-shrine','小僵尸','香烟还在慢慢飘。有人给这山野留了一点暖意，我也不扰它。',4.5,true);
 }else if(target.kind==='altar'){
  if(journey.altar&&journey.seal){
   discover('record');showLine('return-record','小僵尸','残簿记着：无名客，夜半入庄。画像、红绳、那位无名客……难道说的是我？',5.5,true);
  }else{discover('altar');showLine('altar','小僵尸','三清画像静静望着堂中。总觉得在哪里见过。',3.5,true);}
 }else if(target.open){showLine('coffin-open','小僵尸','这口棺材，倒像是给我留的。若不是还想找找来路，真想躺进去歇一会儿。',4.5,true);}
 else if(target.bound){discover('seal');showLine('coffin-seal','小僵尸','红绳还在……是有人不愿里头的客人出来，还是怕外头的人进去？',4.5,true);}
 else showLine('coffin-plain','小僵尸','这里的棺木都安安静静的。别吵醒里面的客人。',3.5,true);
 goal();
};
$('#journalToggle').onclick=()=>journalOpen(true);$('#journalClose').onclick=()=>journalOpen(false);
$('#journal').addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();journalOpen(false);}});
""")
rep("seenStory.clear();storyHistory=[];interactions=[];storyUntil=0;","seenStory.clear();storyHistory=[];interactions=[];storyUntil=storyClock=0;storyActive=null;storyQueue=[];storyDisplayed.clear();roadFindings.clear();journalOpen(false);")
rep("story:storyHistory.slice(),journey:","story:storyHistory.slice(),storyXIII:storyState(),journey:")
rep("window.hallEvidence={","""window.hallEvidence={xiiiVisit:(xx,zz)=>{if(!new URLSearchParams(location.search).has('genesisTest'))throw Error('test only');if(!allowed(xx,zz))throw Error('blocked test point');x=xx;z=zz;gait.reset();playerStep(0);return playerInfo();},xiiiSites:()=>{if(!new URLSearchParams(location.search).has('genesisTest'))throw Error('test only');return {lamp:returnRoad.lamp.slice(),shrine:returnRoad.shrine.slice(),coffins:H.objects.map(o=>({...o})),altar:[0,2.27]};},xiiiAllowed:(xx,zz)=>{if(!new URLSearchParams(location.search).has('genesisTest'))throw Error('test only');return allowed(xx,zz);},""")
p=E/'controller-check.js';p.write_text(g);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
packed=bytearray(gzip.compress(g.encode(),compresslevel=6,mtime=0));packed[9]=255
enc=base64.b64encode(packed).decode();s=s[:m[4].start(2)]+enc+s[m[4].end(2):]
def htmlrep(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a))
 s=s.replace(a,b)
htmlrep('<title>华夏志怪 · 万物通灵</title>','<title>华夏志怪 · 一路有情</title>')
htmlrep('<h1>华夏志怪 · 万物通灵</h1>','<h1>华夏志怪 · 一路有情</h1>')
htmlrep('RETURN XI<br>万物通灵','RETURN XIII<br>一路有情')
htmlrep('<button id="restart">归位</button></div><div id="storyline"', '<button id="journalToggle" aria-expanded="false" aria-controls="journal">见闻</button><button id="restart">归位</button></div><section id="journal" hidden role="dialog" aria-label="山野见闻" aria-modal="true"><div class="journalSheet"><header><strong>山野见闻</strong><button id="journalClose">返回</button></header><div id="journalEntries"></div></div></section><div id="storyline"')
htmlrep('</style>','''#journal{position:fixed;inset:0;z-index:12;display:grid;place-items:center;background:#080b11ba;padding:16px;touch-action:auto}#journal[hidden]{display:none}.journalSheet{width:min(92vw,560px);max-height:82dvh;display:flex;flex-direction:column;background:#191c24;border:1px solid #af8d5d80;border-radius:8px;box-shadow:0 12px 40px #0008}.journalSheet header{display:flex;justify-content:space-between;align-items:center;padding:10px 14px;border-bottom:1px solid #af8d5d44;color:#e3c698}.journalSheet header button{min-height:38px}#journalEntries{overflow:auto;overscroll-behavior:contain;padding:0 14px 12px;line-height:1.65;font-size:14px;touch-action:pan-y}#journalEntries p{margin:0;padding:10px 0;border-bottom:1px solid #af8d5d26}#journalEntries strong{color:#d8b986;font-weight:500}@media(max-height:460px){.journalSheet{max-height:88dvh}#journalEntries{font-size:13px}}
</style>''')
m2=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m2)==len(m)
preserved={str(i):sha(m[i][2].encode()) for i in range(7) if i!=4}
assert all(sha(m2[int(i)][2].encode())==v for i,v in preserved.items())
out=R/'_site/preview/return-xiii';out.mkdir(parents=True,exist_ok=True);(out/'index.html').write_bytes(s.encode())
(E/'XIII-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'unchanged_script_payloads':preserved,'changes':changes,'scope':'story controller and journal UI; no new scene, geometry, audio assets or audio system changes'},ensure_ascii=False,indent=2))
print('XIII built',len(s.encode()),sha(s.encode()),flush=True)
