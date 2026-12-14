from pathlib import Path
import hashlib,json,sys,re,subprocess
src=Path(sys.argv[1]).read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src)=='d5676271f2b5cb6244de12823916127ef0757bce6c0312ec860d88f13751f7c9'
s=src.decode()
a="$('#perspective').setAttribute('aria-pressed',String(third));};"
b="$('#perspective').setAttribute('aria-pressed',String(third));if(R)view();};"
assert s.count(a)==1;s=s.replace(a,b,1)
# Performance telemetry is accessible on the phone without opening the large diagnostic panel.
a='<button id="perspective"';b='<button id="perfReadout" title="帧率与画质（点击复制诊断数据）">FPS —</button><button id="perspective"'
assert s.count(a)==1;s=s.replace(a,b,1)
a="let m=metrics(samples),s=R.stat();stats.textContent="
b="let m=metrics(samples),s=R.stat();const hud=$('#perfReadout'),label=(m.fps==null?'—':Math.round(m.fps))+' FPS · '+Math.round(scale*100)+'%';if(hud.textContent!==label)hud.textContent=label;stats.textContent="
assert s.count(a)==1;s=s.replace(a,b,1)
a="window.hallEvidence={quality:";b="$('#perfReadout').onclick=()=>download('zhiguai-performance.json',JSON.stringify({...report(samples),rawRAF:samples.slice()},null,2),'application/json');window.hallEvidence={quality:"
assert s.count(a)==1;s=s.replace(a,b,1)
out=Path(sys.argv[2]);out.write_bytes(s.encode())
x,y=[re.findall(r'<script>(.*?)</script>',q,re.S) for q in (src.decode(),s)]
assert len(x)==len(y)==7 and x[:5]==y[:5] and x[6]==y[6]
for j,z in enumerate(y):
 p=out.parent/f'.check-{j}.js';p.write_text(z);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
(out.parent/'fix-report.json').write_text(json.dumps({'source_sha256':sha(src),'output_sha256':sha(out.read_bytes()),'bytes':out.stat().st_size,'unchanged_engine_scene_hero_renderer':True,'change':'immediate view state, visible performance readout and downloadable raw RAF'},indent=2))
