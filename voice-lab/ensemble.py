"""Four-role independent audition; preserve actual accepted B recordings and listen WAVs."""
import base64, hashlib, html, json, os, random, shutil, socket, subprocess, sys, time, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'voice-lab/ensemble-contract.json').read_text(encoding='utf-8'))
PREV=ROOT/'prior-ensemble'
OUT=ROOT/'ensemble-evidence'
OUT.mkdir(exist_ok=True)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def preserve():
    s=json.loads((PREV/'source.json').read_text())
    assert (s['model'],s['revision'],s['license'])==(C['model'],C['revision'],C['license'])
    key=json.loads((PREV/'blind-key.json').read_text())
    assert all(key[k]=='B' for k in ['earth-1','watch-2','priest-1','guardian-2'])
    report=json.loads((PREV/'generation.json').read_text())
    anchor_listen={}
    for k,r in C['roles'].items():
        n=f'{k}-B.wav'
        record=next(x for x in report if x['role']==k and x['variant']=='B')
        assert record['text']==r['line'] and record['sha256']==C['accepted'][n]
        assert sha(PREV/n)==C['accepted'][n],n
        shutil.copyfile(PREV/n,OUT/n)
        assert sha(OUT/n)==C['accepted'][n]
        n=f'{k}-B-listen.wav'
        shutil.copyfile(PREV/n,OUT/n)
        anchor_listen[n]=sha(PREV/n)
        assert sha(OUT/n)==anchor_listen[n]
    for n in ['source.json','generation.json','blind-key.json','dependencies.txt']:
        shutil.copyfile(PREV/n,OUT/('prior-'+n))
    dump(OUT/'accepted.json',{'source':C['prior'],'sha256':C['accepted'],'listen_sha256':anchor_listen,'feedback':'B samples initially accepted; preserve as comparison, not release approval'})
def prepare():
    from huggingface_hub import HfApi,snapshot_download
    old=json.loads((PREV/'source.json').read_text())
    info=HfApi().model_info(C['model'],revision=C['revision'])
    assert info.sha==C['revision'] and info.card_data.to_dict().get('license')==C['license']
    p=Path(snapshot_download(C['model'],revision=C['revision'],allow_patterns=list(old['files'])))
    for n,h in old['files'].items():assert sha(p/n)==h,n
    dump(OUT/'source.json',old)
    (OUT/'model-path.txt').write_text(str(p))
def render():
    baseline=json.loads((OUT/'accepted.json').read_text())
    sections=[];key={};listen={};count=0
    for i,(k,r) in enumerate(C['roles'].items()):
        variants=[v for v in ['B','J','K'] if (OUT/f'{k}-{v}.wav').is_file()]
        random.Random(20261230+i).shuffle(variants)
        blocks=[]
        for j,v in enumerate(variants,1):
            p=OUT/f'{k}-{v}.wav';norm=OUT/f'{k}-{v}-listen.wav'
            if v=='B':assert sha(norm)==baseline['listen_sha256'][norm.name]
            else:subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(p),'-af','loudnorm=I=-20:TP=-2:LRA=7','-ar','24000','-ac','1',str(norm)],check=True)
            with wave.open(str(norm),'rb') as w:assert w.getframerate()==24000 and w.getnchannels()==1 and w.getnframes()>0
            key[f'{k}-{j}']=v;listen[norm.name]=sha(norm)
            encoded=base64.b64encode(norm.read_bytes()).decode()
            blocks.append(f'<label>样本 {j}<audio controls preload="none" src="data:audio/wav;base64,{encoded}"></audio></label>')
        count+=len(variants)
        sections.append('<section><h2>'+html.escape(r['name'])+'</h2><p>'+html.escape(r['line'])+'</p>'+''.join(blocks)+'</section>')
    dump(OUT/'blind-key.json',key);dump(OUT/'listen-hashes.json',listen)
    status='完整十二段对照' if count==12 else f'尚未完成：当前 {count}/12 段'
    page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>千人千声 · 四角色盲听</title><style>body{font:16px system-ui;background:#172a36;color:#f4e6cc;max-width:760px;margin:auto;padding:22px}section{background:#233d49;border:1px solid #8a8061;border-radius:14px;padding:16px;margin:12px 0}h1,h2{color:#efd294}label{display:block;margin:12px 0}audio{display:block;width:100%;max-width:440px;margin:7px 0}</style><h1>千人千声 · 四角色盲听</h1><p>'+status+'。每位角色保留上轮认可的声音，与两段新候选随机比较。编号各自独立；请先试听再看答案。完全离线，无自动播放。</p>'+''.join(sections)+'</html>'
    (OUT/'index.html').write_text(page,encoding='utf-8')
def generate():
    import torch,numpy as np,soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(min(4,os.cpu_count() or 2))
    p=(OUT/'model-path.txt').read_text()
    original_connect=socket.socket.connect
    def blocked(*args,**kwargs):raise RuntimeError('network disabled during generation')
    socket.socket.connect=blocked
    try:
        m=Qwen3TTSModel.from_pretrained(p,device_map='cpu',dtype=torch.float32,attn_implementation='sdpa',local_files_only=True)
        report=[]
        for k,r in C['roles'].items():
            for v,style in r['styles'].items():
                torch.manual_seed(r['seeds'][v]);t=time.monotonic()
                with torch.inference_mode():
                    waves,sr=m.generate_voice_design(text=r['line'],language='Chinese',instruct=style,max_new_tokens=512)
                x=np.asarray(waves[0],dtype=np.float32).reshape(-1)
                assert np.isfinite(x).all() and sr==24000 and .5<=len(x)/sr<=40
                peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)))
                assert peak>.01 and rms>.001
                dst=OUT/f'{k}-{v}.wav';sf.write(dst,x/max(1.,peak/.95),sr,subtype='PCM_16')
                rec={'role':k,'variant':v,'seed':r['seeds'][v],'text':r['line'],'style':style,'seconds':len(x)/sr,'sample_rate':sr,'peak':peak,'rms':rms,'runtime_seconds':time.monotonic()-t,'sha256':sha(dst)}
                report.append(rec);dump(OUT/'generation.json',report);print(rec,flush=True)
                render()
        assert len(report)==8 and len({r['sha256'] for r in report}|set(C['accepted'].values()))==12
        assert all(sha(OUT/n)==h for n,h in C['accepted'].items())
        assert len(json.loads((OUT/'blind-key.json').read_text()))==12
    finally:socket.socket.connect=original_connect
if __name__=='__main__':
    {'preserve':preserve,'prepare':prepare,'generate':generate,'render':render}[sys.argv[1]]()
