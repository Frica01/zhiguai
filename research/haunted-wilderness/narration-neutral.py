"""VOICE STUDIO: three anonymous same-line candidates. Actual model fixed; no adoption before human choice."""
from pathlib import Path
import json,hashlib,sys,socket,time,os,random,base64,subprocess,wave
E=Path('haunted-neutral-voice-evidence');E.mkdir(exist_ok=True)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def dump(n,x):(E/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
C=json.loads(Path('selected-voice-assets/source.json').read_text())
line='荒山无主，孤坟无名。月冷风寒，棺中却有一声轻响。'
# Round II: all old samples rejected; shared restrained prosody, three timbre directions.
styles=["原创普通话旁白，成年偏中低音，中性冷静的语调，平实叙述客观事实，音高变化小，句间停顿自然，清晰但不强调词语，正常稍慢语速，声音干净，不表演，不讲故事腔，不压嗓，不营造悬念或悲伤，无笑意、哭腔、气声或混响。","原创普通话旁白，成年中性音色，男女辨识感弱、清透平直，像客观纪录片解说，安静疏离但自然，语速平稳，不拖尾，不渲染氛围，不抑扬顿挫，末句和前两句同等平静，无情绪化重音、沙哑、气声或耳语。","原创普通话旁白，成年柔和偏女中音，清冷、淡然、客观陈述，咬字自然不夸张，适中略慢语速，标点处短暂停顿，句尾自然落下，不演绎神秘、悲伤、惊吓或温柔关怀，不朗诵，不播音腔，不加混响。"]

if sys.argv[1]=='prepare':
 from huggingface_hub import HfApi,snapshot_download
 info=HfApi().model_info(C['model'],revision=C['revision']);assert info.sha==C['revision'] and info.card_data.to_dict().get('license')==C['license']
 p=Path(snapshot_download(C['model'],revision=C['revision'],allow_patterns=list(C['files'])))
 for n,h in C['files'].items():assert sha(p/n)==h,n
 dump('source.json',C);(E/'model-path.txt').write_text(str(p));sys.exit(0)
import torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(min(4,os.cpu_count() or 1))
def deny(*a,**k):raise RuntimeError('network disabled during inference')
socket.socket.connect=deny
m=Qwen3TTSModel.from_pretrained((E/'model-path.txt').read_text(),device_map='cpu',dtype=torch.float32,attn_implementation='sdpa',local_files_only=True)
order=list(range(3));random.Random(2026121002).shuffle(order);key={};reports=[]
for i,style in enumerate(styles):
 t=time.monotonic();torch.manual_seed(202612110+i)
 with torch.inference_mode():waves,sr=m.generate_voice_design(text=line,language='Chinese',instruct=style,max_new_tokens=512)
 x=np.asarray(waves[0],dtype=np.float32).reshape(-1);assert np.isfinite(x).all() and sr==24000 and .5<len(x)/sr<40
 peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)));assert peak>.01 and rms>.001
 p=E/f'raw-{i}.wav';sf.write(p,x/max(1,peak/.95),sr,subtype='PCM_16')
 label=order.index(i)+1;listen=E/f'sample-{label}.wav'
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(p),'-af','loudnorm=I=-20:TP=-2:LRA=7','-ar','24000','-ac','1',str(listen)],check=True)
 with wave.open(str(listen)) as w:assert w.getframerate()==24000 and w.getnchannels()==1 and w.getnframes()>0
 key[str(label)]=i;reports.append({'style':style,'seed':202612110+i,'line':line,'seconds':len(x)/sr,'peak':peak,'rms':rms,'runtime_seconds':time.monotonic()-t,'raw_sha256':sha(p),'listen_sha256':sha(listen)})
 dump('blind-key.json',key);dump('generation.json',reports)
 page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>荒山诡夜 · 第二轮旁白盲听</title><style>body{font:16px/1.7 system-ui;background:#14212c;color:#e8e4da;max-width:680px;margin:auto;padding:20px}section{background:#223442;border:1px solid #455764;border-radius:14px;padding:16px;margin:12px 0}h1{color:#e8d1a4}audio{display:block;width:100%;margin:12px 0}label{display:block;padding:8px}button,textarea{font:inherit;width:100%;box-sizing:border-box;border-radius:8px;padding:10px;margin:8px 0}button{background:#e0ca9e;color:#17232d;border:0}textarea{background:#10202c;color:#eee;border:1px solid #455764}small{color:#adbcc8}</style><h1>荒山诡夜 · 第二轮盲听</h1><p>'+line+'</p><small>同一台词，统一试听条件；匿名编号仅本轮有效。已生成 '+str(len(reports))+'/3 段。</small><form id="vote">'
 for j in range(1,4):
  s=E/f'sample-{j}.wav'
  if s.exists():page+=f'<section><strong>样本 {j}</strong><audio controls preload="none" src="data:audio/wav;base64,{base64.b64encode(s.read_bytes()).decode()}"></audio><label><input type="radio" name="pick" value="{j}"> 选择样本 {j}</label></section>'
 page+='<label><input type="radio" name="pick" value="none"> 三个都不满意</label><label>补充听感（可选）<textarea id="feedback" rows="3" placeholder="哪里还不够自然？"></textarea></label><button type="button" id="copy">复制选择结果</button><textarea id="result" readonly rows="3" aria-label="选择结果"></textarea><p id="status" role="status"></p></form><script>const audios=[...document.querySelectorAll("audio")];audios.forEach(a=>a.addEventListener("play",()=>audios.forEach(b=>{if(a!==b)b.pause()})));document.getElementById("copy").onclick=async()=>{const p=document.querySelector("input[name=pick]:checked"),st=document.getElementById("status");if(!p){st.textContent="请先选择";return}const s="荒山诡夜第二轮旁白："+(p.value==="none"?"全部拒绝":"选择样本 "+p.value)+"。"+document.getElementById("feedback").value;const r=document.getElementById("result");r.value=s;try{await navigator.clipboard.writeText(s);st.textContent="已复制"}catch(e){r.focus();r.select();st.textContent="请手动复制选中的结果"}};</script>'
 (E/'index.html').write_text(page+'</html>',encoding='utf-8')

assert len(reports)==3 and len({r['raw_sha256'] for r in reports})==3
