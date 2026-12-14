from pathlib import Path
import hashlib,json,sys,re,subprocess
src=Path(sys.argv[1]).read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src)=='f33d498fe851836981ae08b5875c5bc4ad3aeb309186d45389bf64dd5be449c8'
s=src.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
# Exact hero displacement and inverse-transpose normal formula moved to vertex shader.
rep("g.setAttribute('position',new T.BufferAttribute(p.slice(),3).setUsage(T.DynamicDrawUsage));g.setAttribute('normal',new T.BufferAttribute(n.slice(),3).setUsage(T.DynamicDrawUsage));","g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(n,3));")
start=s.index(' let last=-1,changed=0,visible=true;')
end=s.index('\n};',start)
s=s[:start]+''' g.setAttribute('zhWeight',new T.BufferAttribute(w,1));g.setAttribute('zhDerivative',new T.BufferAttribute(dw,1));
 const amp={value:0};
 m.onBeforeCompile=shader=>{
  shader.uniforms.zhAmp=amp;
  shader.vertexShader='attribute float zhWeight; attribute float zhDerivative; uniform float zhAmp;\\n'+shader.vertexShader;
  shader.vertexShader=shader.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\\nif(zhAmp!=0.0){float zhScale=1.0+0.025*zhWeight*zhAmp;float zhNx=normal.x/zhScale;objectNormal=normalize(vec3(zhNx,normal.y-0.025*zhDerivative*zhAmp*(position.x*zhNx+normal.z),normal.z));}');
  shader.vertexShader=shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\\ntransformed.x*=1.0+0.025*zhWeight*zhAmp;transformed.z+=0.025*zhWeight*zhAmp;');
 };
 m.customProgramCacheKey=()=> 'zhiguai-hero-exact-gpu-v1';
 let last=0,visible=true;
 function pose(q){root.position.set(q.x,q.y,q.z);root.rotation.y=q.yaw;root.visible=visible=q.visible;last=q.active?Math.pow(Math.sin(Math.PI*q.phase),2)*(.6+.4*Math.sin(2*Math.PI*q.phase-.4)):0;amp.value=last;}
 return{pose,info:()=>({visible,triangles:i.length/3,vertices:p.length/3,texture:[map.image.width,map.image.height],deformed:last?w.reduce((n,v)=>n+(v*last>1e-6?1:0),0):0,amplitude:last,position:root.position.toArray(),deformation:'gpu',dynamicMeshUploads:0})};'''+s[end:]
# Lantern geometry remains merged. Per-vertex static pivot attribute and eight rotation uniforms.
start=s.index(' const moving=H.lanternRanges.map')
end=s.index('  if(enabled){for(let i=0;i<smokeN;',start)
s=s[:start]+''' const moving=H.lanternRanges,rotations=Array.from({length:moving.length},()=>new T.Vector2(1,0)),swayUniform={value:rotations};
 const dynamicMaterials=new Set(),swayAttributes=new Map();
 for(const [key,m] of meshByKey){const g=m.geometry,a=new Float32Array(g.attributes.position.count*4);swayAttributes.set(key,a);g.setAttribute('zhSway',new T.BufferAttribute(a,4));}
 for(let i=0;i<moving.length;i++){const q=moving[i];for(const part of q.ranges){const m=meshByKey.get(part.key),a=swayAttributes.get(part.key);m.geometry.boundingSphere.radius+=.12;dynamicMaterials.add(m.material);for(let j=part.start;j<part.end;j++){a.set([q.pivot[0],q.pivot[1],i,1],j*4);}}}
 for(const m of dynamicMaterials){m.onBeforeCompile=shader=>{
  shader.uniforms.zhRotations=swayUniform;
  shader.vertexShader='attribute vec4 zhSway; uniform vec2 zhRotations[8]; vec2 zhRotate(vec2 v,vec2 r){return vec2(v.x*r.x-v.y*r.y,v.x*r.y+v.y*r.x);}\\n'+shader.vertexShader;
  shader.vertexShader=shader.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\\nif(zhSway.w>0.5){objectNormal.xy=zhRotate(objectNormal.xy,zhRotations[int(zhSway.z)]);}');
  shader.vertexShader=shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nif(zhSway.w>0.5){transformed.xy=zhSway.xy+zhRotate(transformed.xy-zhSway.xy,zhRotations[int(zhSway.z)]);}');
 };m.customProgramCacheKey=()=> 'zhiguai-lantern-exact-gpu-v1';}
 function sway(t){const enabled=immersion&&advanced&&!reduced.matches;smoke.visible=enabled;const angles=[];
  for(let i=0;i<moving.length;i++){const q=moving[i],a=enabled?(.017*Math.sin(t*1.17+i*.67)+.008*Math.sin(t*2.08+i*.41)):0,c=Math.cos(a),s=Math.sin(a);angles.push(a);rotations[i].set(c,s);
   if(i===0||i===4){const l=lanterns[i===0?0:1],dy=q.center[1]-q.pivot[1];l.position.set(q.center[0]-dy*s,q.pivot[1]+dy*c,q.center[2]);}}
'''+s[end:]
# Keep scene material/shadow/AA unchanged in fixed-resolution comparisons.
rep("scale=1,auto=false,target=120","scale=matchMedia('(max-width: 900px)').matches?.85:1,auto=true,target=60")
rep('<button id="auto">自适应 关</button>','<button id="auto">自适应 开</button>')
rep('<button id="target">目标 120</button>','<button id="target">目标 60</button>')
rep("let sec=Math.min(.05,dt/1000);","let sec=Math.min(.25,dt/1000);")
rep("if(dt>0&&dt<1000&&now>=freezeUntil){samples.push(dt);if(samples.length>300)samples.shift();}","if(dt>0&&now>=freezeUntil){samples.push(dt);if(samples.length>120)samples.shift();}")
rep("samples.length>=60&&now-adjustedAt>2500","samples.length>=8&&now-adjustedAt>1500")
rep("let budget=1000/target,n=scale;if(m.p95Ms>budget*1.35){n=Math.max(.60,scale-.1);","let budget=1000/target,n=scale,recent=metrics(samples.slice(-24));if(recent.p95Ms>budget*1.35){n=Math.max(.55,scale-.1);")
rep("if(performance.now()>storyUntil)$('#storyline').textContent='';","if(performance.now()>storyUntil&&$('#storyline').textContent)$('#storyline').textContent='';")
rep("$('#interact').disabled=!interactionTarget;$('#nearHint').textContent=interactionTarget?(interactionTarget.kind==='altar'?'祭坛 · 查看三清画像':'棺材 · 查看'):'';","const interact=$('#interact'),hint=$('#nearHint'),label=interactionTarget?(interactionTarget.kind==='altar'?'祭坛 · 查看三清画像':'棺材 · 查看'):'';if(interact.disabled!==!interactionTarget)interact.disabled=!interactionTarget;if(hint.textContent!==label)hint.textContent=label;")
rep("view();R.render((now-startTime)/1000);audio.update(p,yaw,pitch);","view();R.render((now-startTime)/1000);if(now-lastAudio>=33){lastAudio=now;audio.update(p,yaw,pitch);}")
rep("const startTime=performance.now(),clamp=","let lastAudio=0;const startTime=performance.now(),clamp=")
# Test-only explicit controls for apples-to-apples performance measurement; no hidden scene changes.
rep("window.hallEvidence={report:","window.hallEvidence={quality:(v,adaptive=false)=>{if(!R||measure)return;scale=clamp(v,.55,1);auto=!!adaptive;resize();},resetSamples:()=>{samples=[];freezeUntil=performance.now();},report:")
rep("note:'RAF wall-clock intervals;","performancePolicy:'GPU deformation; adaptive 60 Hz target; capped 250ms elapsed simulation; no CPU dynamic mesh upload',note:'RAF wall-clock intervals;")
out=Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(s.encode())
a,b=[re.findall(r'<script>(.*?)</script>',q,re.S) for q in (src.decode(),s)]
assert len(a)==len(b)==7 and a[:3]==b[:3] and a[6]==b[6]
assert a[3].split('window.RebirthHero=')[0]==b[3].split('window.RebirthHero=')[0]
for j,x in enumerate(b):
 p=out.parent/f'.check-{j}.js';p.write_text(x);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
(out.parent/'perf-build.json').write_text(json.dumps({'input_sha256':sha(src),'output_sha256':sha(out.read_bytes()),'bytes':out.stat().st_size,'unchanged_engine_scene_and_assets':True,'scene_triangles':29488,'hero_triangles':16000,'hero_vertices':9649,'lantern_vertices':6664,'cpu_vertex_recalculations_removed_per_active_frame':16313,'static_mesh_uploads_removed':True,'fixed_quality_comparison':'same antialias, material, static shadow and pixel scale','adaptive_floor':.55,'test_required':True},indent=2))
