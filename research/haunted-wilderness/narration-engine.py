"""Independent alternative-engine audition. No production voice mutation."""
from pathlib import Path
import hashlib,json,random,base64,subprocess,wave,time,socket
import numpy as np,torch,soundfile as sf
from huggingface_hub import HfApi,hf_hub_download
E=Path('haunted-voice-engine-evidence');E.mkdir(exist_ok=True)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def dump(n,v):(E/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
repo='hexgrad/Kokoro-82M-v1.1-zh';rev='4f4ed9d286bcdaea692b6d514eaf14dd8af9602f'
line='荒山无主，孤坟无名。月冷风寒，棺中却有一声轻响。'
voices=['zf_001','zf_002','zm_010'];files=['config.json','kokoro-v1_1-zh.pth']+['voices/'+v+'.pt' for v in voices]
t=time.monotonic();torch.set_num_threads(4)
info=HfApi().model_info(repo,revision=rev,files_metadata=True);assert info.sha==rev and info.card_data.to_dict().get('license')=='apache-2.0'
paths={};hashes={}
for n in files:
 entry=next(x for x in info.siblings if x.rfilename==n);p=Path(hf_hub_download(repo,n,revision=rev));paths[n]=p;hashes[n]=sha(p)
 if entry.lfs:assert hashes[n]==entry.lfs.sha256,n
assert hashes[files[1]]=='b1d8410fa44dfb5c15471fd6c4225ea6b4e9ac7fa03c98e8bea47a9928476e2b'
dump('source.json',{'repo':repo,'revision':rev,'license':'apache-2.0','files':hashes,'note':'Official supplied voices only. Model card describes licensed professional Chinese dataset; no reference cloning. Candidate use only.'})
print('weights_verified',time.monotonic()-t,flush=True)
from kokoro import KModel,KPipeline
# Explicit local paths avoid any mutable model revision. No network during inference.
def deny(*a,**k):raise RuntimeError('network disabled in synthesis')
socket.socket.connect=deny
model=KModel(repo_id=repo,config=str(paths['config.json']),model=str(paths[files[1]])).to('cpu').eval()
pipeline=KPipeline(lang_code='z',repo_id=repo,model=model,device='cpu')
order=list(range(3));random.Random(202612104).shuffle(order);key={};records=[]
for i,v in enumerate(voices):
 start=time.monotonic();pack=torch.load(paths['voices/'+v+'.pt'],map_location='cpu',weights_only=True)
 with torch.inference_mode():
  x=np.concatenate([r.audio.detach().cpu().numpy().reshape(-1) if torch.is_tensor(r.audio) else np.asarray(r.audio).reshape(-1) for r in pipeline(line,voice=pack,speed=.95) if r.audio is not None])
 assert np.isfinite(x).all() and .7<len(x)/24000<30
 peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)));assert .01<peak and rms>.001
 raw=E/f'raw-{i}.wav';sf.write(raw,x/max(1,peak/.95),24000,subtype='PCM_16')
 j=order.index(i)+1;p=E/f'sample-{j}.wav'
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(raw),'-af','loudnorm=I=-20:TP=-2:LRA=7','-ar','24000','-ac','1',str(p)],check=True)
 with wave.open(str(p)) as w:assert w.getframerate()==24000 and w.getnchannels()==1 and w.getnframes()>0
 key[str(j)]=i;records.append({'voice':v,'line':line,'raw_sha256':sha(raw),'listen_sha256':sha(p),'seconds':len(x)/24000,'peak':peak,'rms':rms,'runtime_seconds':time.monotonic()-start})
 dump('blind-key.json',key);dump('generation.json',records)
 print('candidate_ready',len(records),time.monotonic()-t,flush=True)
 page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>荒山诡夜 · 新路线盲听</title><style>body{font:17px/1.65 system-ui;background:#14212c;color:#e8e4da;max-width:680px;margin:auto;padding:20px}section{background:#223442;border:1px solid #455764;border-radius:14px;padding:16px;margin:12px 0}h1{color:#e8d1a4}audio,textarea,button{display:block;width:100%;box-sizing:border-box;margin:12px 0}textarea,button{font:inherit;padding:9px}label{display:block;padding:6px}</style><h1>荒山诡夜 · 新路线盲听</h1><p>'+line+'</p><p>匿名编号仅本轮有效。'+str(len(records))+'/3 段。请判断是否自然，不必勉强选出一个。</p>'
 for k in range(1,4):
  a=E/f'sample-{k}.wav'
  if a.is_file():page+=f'<section><b>样本 {k}</b><audio controls preload="none" src="data:audio/wav;base64,{base64.b64encode(a.read_bytes()).decode()}"></audio><label><input type="radio" name="pick" value="{k}">选择样本 {k}</label></section>'
 page+='<label><input type="radio" name="pick" value="none">全部拒绝</label><textarea id="feedback" rows="3" placeholder="补充听感（可选）"></textarea><button id="copy">复制选择</button><textarea id="result" readonly rows="3"></textarea><p id="status"></p><script>const a=[...document.querySelectorAll("audio")];a.forEach(x=>x.addEventListener("play",()=>a.forEach(y=>{if(x!==y)y.pause()})));document.getElementById("copy").onclick=async()=>{const p=document.querySelector("input[name=pick]:checked");if(!p)return;const r=document.getElementById("result");r.value="荒山诡夜新路线旁白："+(p.value==="none"?"全部拒绝":"选择样本 "+p.value)+"。"+document.getElementById("feedback").value;try{await navigator.clipboard.writeText(r.value);document.getElementById("status").textContent="已复制"}catch(e){r.focus();r.select();document.getElementById("status").textContent="请手动复制"}};</script></html>'
 (E/'index.html').write_text(page,encoding='utf-8')
assert len(records)==3 and len({r['raw_sha256'] for r in records})==3
