"""VOICE STUDIO: three anonymous same-line candidates. Actual model fixed; no adoption before human choice."""
from pathlib import Path
import json,hashlib,sys,socket,time,os,random,base64,subprocess,wave
E=Path('haunted-voice-evidence');E.mkdir(exist_ok=True)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def dump(n,x):(E/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
C=json.loads(Path('selected-voice-assets/source.json').read_text())
line='荒山无主，孤坟无名。月冷风寒，棺中却有一声轻响。'
styles=['原创虚构成年男性旁白，低中音，自然朴素地讲故事，节制，清晰停顿，像夜里讲一件古怪旧事，不用播音腔，不刻意压嗓。','原创虚构成年男性旁白，略有苍老沧桑感，慢而不拖，微微沙哑，句尾自然收住，留白明显，不故作恐怖。','原创虚构成年男性旁白，安静沉稳，气息自然，带一点神秘，前两句平淡，末句略有悬念，轻重音清楚，拒绝朗诵腔。']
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
order=list(range(3));random.Random(20261210).shuffle(order);key={};reports=[]
for i,style in enumerate(styles):
 t=time.monotonic();torch.manual_seed(202612100+i)
 with torch.inference_mode():waves,sr=m.generate_voice_design(text=line,language='Chinese',instruct=style,max_new_tokens=512)
 x=np.asarray(waves[0],dtype=np.float32).reshape(-1);assert np.isfinite(x).all() and sr==24000 and .5<len(x)/sr<40
 peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)));assert peak>.01 and rms>.001
 p=E/f'raw-{i}.wav';sf.write(p,x/max(1,peak/.95),sr,subtype='PCM_16')
 label=order.index(i)+1;listen=E/f'sample-{label}.wav'
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(p),'-af','loudnorm=I=-20:TP=-2:LRA=7','-ar','24000','-ac','1',str(listen)],check=True)
 with wave.open(str(listen)) as w:assert w.getframerate()==24000 and w.getnchannels()==1 and w.getnframes()>0
 key[str(label)]=i;reports.append({'style':style,'seed':202612100+i,'line':line,'seconds':len(x)/sr,'peak':peak,'rms':rms,'runtime_seconds':time.monotonic()-t,'raw_sha256':sha(p),'listen_sha256':sha(listen)})
 dump('blind-key.json',key);dump('generation.json',reports)
 page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>荒山诡夜 · 旁白盲听</title><style>body{font:17px system-ui;background:#162231;color:#e9e5dc;max-width:660px;margin:auto;padding:24px}audio{display:block;width:100%;margin:12px 0 24px}</style><h1>荒山诡夜 · 旁白盲听</h1><p>'+line+'</p><p>请独立试听；可全部拒绝。'+str(len(reports))+'/3 段已生成。</p>'
 for j in range(1,4):
  s=E/f'sample-{j}.wav'
  if s.exists():page+=f'<label>样本 {j}<audio controls preload="none" src="data:audio/wav;base64,{base64.b64encode(s.read_bytes()).decode()}"></audio></label>'
 (E/'index.html').write_text(page+'</html>',encoding='utf-8')
assert len(reports)==3 and len({r['raw_sha256'] for r in reports})==3
