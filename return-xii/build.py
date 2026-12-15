import pathlib,hashlib,json,re,gzip,base64,subprocess,zipfile,sys
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
raw=zipfile.ZipFile(sys.argv[1]).read('index.html') if len(sys.argv)>1 else (R/'_xi_original/index.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==18609937 and sha(raw)=='cf6e778c23c99fb361a8dac6b6d9c2469fae7dbd8ab2e9ea9084950d00f1927e'
s=raw.decode();m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
g=gzip.decompress(base64.b64decode(m[4][2])).decode();changes=[]
def rep(a,b):
 global g
 assert g.count(a)==1,(a,g.count(a))
 g=g.replace(a,b);changes.append(a)
rep('let musicWanted=false,musicError=null;', 'let musicWanted=false,musicError=null;const soundXII=!new URLSearchParams(location.search).has("returnXI");')
rep('let ctx,master,nodes=[],wanted=false,err=null;', 'let ctx,master,nodes=[],wanted=false,err=null,mixTime=null;')
rep('[[0,2,-3.15],260,.19],[[0,1.8,2],620,.035]', '[[0,2,-3.15],260,soundXII?.13:.19],[[0,1.8,2],620,soundXII?.065:.035]')
rep('nodes.push({source,pan,gain,amp});}}', '''nodes.push({source,pan,gain,amp});}
 if(soundXII){const b=ctx.createBuffer(1,ctx.sampleRate*12,ctx.sampleRate),d=b.getChannelData(0);let a=0,prev=0;for(let i=0;i<d.length;i++){const t=i/ctx.sampleRate,n=rnd();a=.92*a+.08*n;const hiss=(a-prev)*4;prev=a;const w=.40+.16*Math.sin(2*Math.PI*t/12)+.13*Math.sin(2*Math.PI*t/4);d[i]=hiss*w*Math.min(1,i/1500,(d.length-1-i)/1500);}const source=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain();source.buffer=b;source.loop=true;filter.type='bandpass';filter.frequency.value=1700;filter.Q.value=.65;gain.gain.value=0;source.connect(filter).connect(gain).connect(master);source.start();nodes.push({source,gain,amp:.16});}}''')
rep('const l=ctx.listener,t=ctx.currentTime,c=Math.cos(pitch);','''const l=ctx.listener,t=ctx.currentTime,c=Math.cos(pitch);if(soundXII){const outside=Math.max(0,Math.min(1,(-p[2]-4)/7));const goal=.16+.10*outside;const dt=mixTime===null?.016:Math.min(.25,Math.max(0,t-mixTime));mixTime=t;score.volume+=(goal-score.volume)*(1-Math.exp(-dt/ .55));set(nodes[0].gain.gain,nodes[0].amp*(.3+.7*outside),t);set(nodes[1].gain.gain,nodes[1].amp*(1-.82*outside),t);if(nodes[3])set(nodes[3].gain.gain,nodes[3].amp*outside,t);}''')
rep("kind:'original procedural wind, Web Audio HRTF'", "kind:'original procedural wind, Web Audio HRTF',musicGain:score.volume,rustleGain:nodes[3]?.gain.gain.value??0,doorGain:nodes[0]?.gain.gain.value??0,interiorGain:nodes[1]?.gain.gain.value??0")
# A test-only real PCM tap of both output paths, not enabled for ordinary players.
rep('return {toggle,update,info:', '''return {tap:()=>{if(!new URLSearchParams(location.search).has('genesisTest')||!ctx)throw Error('test only');const media=ctx.createMediaElementSource(score),sum=ctx.createGain(),proc=ctx.createScriptProcessor(2048,2,2),zero=ctx.createGain();zero.gain.value=0;media.connect(ctx.destination);media.connect(sum);master.connect(sum);sum.connect(proc);proc.connect(zero).connect(ctx.destination);window.xiiPCM=[];proc.onaudioprocess=e=>{const a=e.inputBuffer.getChannelData(0),b=e.inputBuffer.getChannelData(1);const x=new Int16Array(a.length*2);for(let i=0;i<a.length;i++){x[2*i]=Math.round(Math.max(-1,Math.min(1,a[i]))*32767);x[2*i+1]=Math.round(Math.max(-1,Math.min(1,b[i]))*32767);}window.xiiPCM.push(Array.from(x));};return ctx.sampleRate;},toggle,update,info:''')
rep('window.hallEvidence={','''window.hallEvidence={xiiMix:(p,yaw=0)=>{if(!new URLSearchParams(location.search).has('genesisTest'))throw Error('test only');audio.update(p,yaw,0);return audio.info();},xiiTap:()=>audio.tap(),''')
p=E/'controller-check.js';p.write_text(g);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
# Normalize gzip OS byte to match the frozen Python 3.13 artifact, preserving the deflate stream.
packed=bytearray(gzip.compress(g.encode(),compresslevel=6,mtime=0));packed[9]=255
enc=base64.b64encode(packed).decode();s=s[:m[4].start(2)]+enc+s[m[4].end(2):]
out=R/'_site/preview/return-xii';out.mkdir(parents=True,exist_ok=True);(out/'index.html').write_text(s)
(E/'XII-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'scene_gzip_sha256':sha(base64.b64decode(m[3][2])),'sources':'existing embedded score and cues; original procedural rustle, no new external assets','changes':changes},ensure_ascii=False,indent=2))
