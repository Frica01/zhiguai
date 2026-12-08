"""Independent, non-production voice micro-lab. No real-person reference audio."""
from pathlib import Path
import os, sys, json, hashlib, base64, time, html, random, subprocess
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'voice-lab-evidence'
OUT.mkdir(exist_ok=True)
MODEL='Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign'
roles=json.loads((ROOT/'voice-lab/roles.json').read_text(encoding='utf-8'))
pack=json.loads((ROOT/'living/voice-pack.json').read_text(encoding='utf-8'))
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def prepare():
    from huggingface_hub import HfApi,snapshot_download
    info=HfApi().model_info(MODEL)
    card=info.card_data.to_dict()
    assert card.get('license')=='apache-2.0',card.get('license')
    path=Path(snapshot_download(MODEL,revision=info.sha,allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.md','LICENSE*','*.tiktoken']))
    inventory={str(p.relative_to(path)):digest(p) for p in path.rglob('*') if p.is_file()}
    assert any(x.endswith('.safetensors') for x in inventory)
    assert (path/'config.json').is_file()
    (OUT/'source.json').write_text(json.dumps({'model':MODEL,'revision':info.sha,'license':card['license'],'files':inventory},indent=2))
    (OUT/'model-path.txt').write_text(str(path))
def generate():
    import torch, soundfile as sf, numpy as np
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(min(4,os.cpu_count() or 2))
    torch.manual_seed(20261208)
    path=(OUT/'model-path.txt').read_text().strip()
    device='cuda:0' if torch.cuda.is_available() else 'cpu'
    model=Qwen3TTSModel.from_pretrained(path,device_map=device,dtype=torch.bfloat16 if device.startswith('cuda') else torch.float32,attn_implementation='sdpa',local_files_only=True)
    report=[]
    # Representative A/B/C first. B/C are two styles of the SAME model, not CosyVoice/IndexTTS.
    order=[('earth','B'),('earth','C')]+[(k,'B') for k in roles if k!='earth']
    for k,variant in order:
        role=roles[k];text=pack[k]['text'] if k in pack else role['text']
        start=time.monotonic()
        with torch.inference_mode():
            wavs,sr=model.generate_voice_design(text=text,language='Chinese',instruct=role['alt'] if variant=='C' else role['style'],max_new_tokens=512)
        x=np.asarray(wavs[0],dtype=np.float32).reshape(-1)
        assert np.isfinite(x).all() and sr>0 and .5<=len(x)/sr<=40
        peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)))
        assert peak>.01 and rms>.001,(peak,rms)
        p=OUT/f'{k}-{variant}.wav';sf.write(p,x/ max(1.,peak/.95),sr,subtype='PCM_16')
        report.append({'role':k,'variant':variant,'text':text,'seconds':len(x)/sr,'runtime_seconds':time.monotonic()-start,'peak':peak,'rms':rms,'sample_rate':sr,'sha256':digest(p),'device':device})
        (OUT/'generation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(report[-1],flush=True)
        render()
def render():
    # Real baseline assets, never substitute empty/missing model clips.
    rng=random.Random(20261208)
    sections=[];key={}
    for k,role in roles.items():
        samples=[]
        if k in pack:
            data=base64.b64decode(pack[k]['mp3'],validate=True)
            assert hashlib.sha256(data).hexdigest()==pack[k]['sha256']
            p=OUT/f'{k}-A.mp3';p.write_bytes(data);samples.append(('A',p))
        for variant in ('B','C'):
            p=OUT/f'{k}-{variant}.wav'
            if p.is_file():samples.append((variant,p))
        rng.shuffle(samples)
        clips=[]
        for i,(variant,p) in enumerate(samples):
            label=str(i+1);key[f'{k}-{label}']=variant
            mime='audio/mpeg' if p.suffix=='.mp3' else 'audio/wav'
            # Match loudness for listening only; retain original source WAV/MP3.
            norm=OUT/f'{k}-{variant}-listen.wav'
            subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(p),'-af','loudnorm=I=-20:TP=-2:LRA=7','-ar','24000','-ac','1',str(norm)],check=True)
            encoded=base64.b64encode(norm.read_bytes()).decode('ascii')
            clips.append(f'<label>样本 {label}<audio controls preload="none" src="data:audio/wav;base64,{encoded}"></audio></label>')
        status='' if len(samples)>=2 else '<p class="note">对照不足，暂不能盲听比较。</p>'
        text=pack[k]['text'] if k in pack else role['text']
        sections.append('<section><h2>'+html.escape(role['name'])+'</h2><p>'+html.escape(text)+'</p>'+status+''.join(clips)+'</section>')
    (OUT/'blind-key.json').write_text(json.dumps(key,ensure_ascii=False,indent=2),encoding='utf-8')
    page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>言有灵犀 · 离线盲听</title><style>body{font:16px system-ui;background:#172a36;color:#f4e6cc;max-width:760px;margin:auto;padding:24px}section{background:#233d49;border:1px solid #8a8061;border-radius:14px;padding:18px;margin:14px 0}h1,h2{color:#efd294}label{display:block;margin:12px 0}audio{display:block;width:100%;max-width:420px;margin:8px 0}.note{color:#b7c7c7}</style><h1>言有灵犀 · 声音盲听</h1><p>试听样本编号每个角色独立。优先评价自然度、情绪、角色匹配，不看答案。原始文件另存；试听文件统一目标响度。缺失样本不冒充实际生成。无自动播放、无网络请求。</p>'''
    (OUT/'index.html').write_text(page+''.join(sections)+'</html>',encoding='utf-8')
if __name__=='__main__':
    {'prepare':prepare,'generate':generate,'render':render}[sys.argv[1]]()
