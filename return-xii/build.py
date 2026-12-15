import pathlib,hashlib,json,re,gzip,base64,subprocess
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
raw=(R/'_xi_original/index.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==18609937 and sha(raw)=='cf6e778c23c99fb361a8dac6b6d9c2469fae7dbd8ab2e9ea9084950d00f1927e'
s=raw.decode();m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
g=gzip.decompress(base64.b64decode(m[4][2])).decode()
changes=[]
def rep(a,b):
 global g
 assert g.count(a)==1,(a,g.count(a))
 g=g.replace(a,b);changes.append(a)
# Use original embedded score and original cue assets; avoid introducing unknown licenses.
rep('score.volume=.33;','score.volume=.24;')
rep('let musicWanted=false,musicError=null;','let musicWanted=false,musicError=null;const soundXII=!new URLSearchParams(location.search).has("returnXI");')
rep('score.volume=.24;','score.volume=.33;')
rep("function update(p,yaw,pitch){if(!ctx||ctx.state!=='running')return;","function update(p,yaw,pitch){if(!ctx||ctx.state!=='running')return;if(soundXII){const outside=Math.max(0,Math.min(1,(-p[2]-4)/7));const goal=.16+.10*outside;score.volume+=(goal-score.volume)*.065;}")
rep('[[0,2,-3.15],260,.19],[[0,1.8,2],620,.035],[[0,2.8,-39],360,.23]','[[0,2,-3.15],260,soundXII?.13:.19],[[0,1.8,2],620,soundXII?.065:.035],[[0,2.8,-39],360,.23]')
# A separate deterministic original outdoor texture, not a field recording.
rep('nodes.push({source,pan,gain,amp});}}','''nodes.push({source,pan,gain,amp});}
 if(soundXII){const b=ctx.createBuffer(1,ctx.sampleRate*12,ctx.sampleRate),d=b.getChannelData(0);let a=0,prev=0;for(let i=0;i<d.length;i++){const t=i/ctx.sampleRate,n=rnd();a=.92*a+.08*n;const hiss=(a-prev)*4;prev=a;const w=.40+.16*Math.sin(2*Math.PI*t/12)+.13*Math.sin(2*Math.PI*t/4);d[i]=hiss*w*Math.min(1,i/1500,(d.length-1-i)/1500);}const source=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain();source.buffer=b;source.loop=true;filter.type='bandpass';filter.frequency.value=1700;filter.Q.value=.65;gain.gain.value=0;source.connect(filter).connect(gain).connect(master);source.start();nodes.push({source,gain,amp:.16});}}''')
rep('const l=ctx.listener,t=ctx.currentTime,c=Math.cos(pitch);','''const l=ctx.listener,t=ctx.currentTime,c=Math.cos(pitch);if(soundXII){const outside=Math.max(0,Math.min(1,(-p[2]-4)/7));set(nodes[0].gain.gain,nodes[0].amp*(.3+.7*outside),t);set(nodes[1].gain.gain,nodes[1].amp*(1-.82*outside),t);if(nodes[3])set(nodes[3].gain.gain,nodes[3].amp*outside,t);}''')
rep('kind:\\'original procedural wind, Web Audio HRTF\\''.replace("\\\\'","'"),"kind:'original procedural wind, Web Audio HRTF',musicGain:score.volume,rustleGain:nodes[3]?.gain.gain.value??0,doorGain:nodes[0]?.gain.gain.value??0,interiorGain:nodes[1]?.gain.gain.value??0")
# test-only control, no changes to normal controller state
rep('window.hallEvidence={','''window.hallEvidence={xiiMix:(p)=>{if(!new URLSearchParams(location.search).has("genesisTest"))throw Error("test only");for(let i=0;i<100;i++)audio.update(p,0,0);return audio.info();},''')
p=E/'controller-check.js';p.write_text(g);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
enc=base64.b64encode(gzip.compress(g.encode(),compresslevel=6,mtime=0)).decode()
s=s[:m[4].start(2)]+enc+s[m[4].end(2):]
s=s.replace('万物通灵','身临其境').replace('RETURN XI<br>','RETURN XII<br>')
out=R/'_site/preview/return-xii';out.mkdir(parents=True,exist_ok=True);(out/'index.html').write_text(s)
(E/'XII-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'scene_gzip_sha256':sha(base64.b64decode(m[3][2])),'sources':'existing project embedded score and crow; original deterministic procedural rustle; no external audio acquired','changes':changes},ensure_ascii=False,indent=2))
