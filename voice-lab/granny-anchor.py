"""F-anchor granny audition. Four accepted voices and F anchor remain byte-for-byte immutable."""
import base64, hashlib, html, json, os, random, shutil, socket, subprocess, sys, time, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'voice-lab/granny-anchor-contract.json').read_text(encoding='utf-8'))
PREV=ROOT/'prior-granny'
OUT=ROOT/'granny-anchor-evidence'
OUT.mkdir(exist_ok=True)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def preserve():
    s=json.loads((PREV/'source.json').read_text())
    assert (s['model'],s['revision'],s['license'])==(C['model'],C['revision'],C['license'])
    key=json.loads((PREV/'blind-key.json').read_text())
    assert key['4']=='F'
    assert json.loads((PREV/'accepted.json').read_text())['sha256']==C['accepted']
    prior_report=json.loads((PREV/'generation.json').read_text())
    assert next(r['sha256'] for r in prior_report if r['variant']=='F')==C['anchor']['granny-F.wav']
    for name,h in (C['accepted']|C['rejected']|C['anchor']).items():
        p=PREV/name
        assert sha(p)==h,name
        shutil.copyfile(p,OUT/name)
        assert sha(OUT/name)==h
    for name in ['source.json','generation.json','blind-key.json','dependencies.txt','accepted.json','prior-source.json','prior-generation.json','prior-blind-key.json']:
        shutil.copyfile(PREV/name,OUT/('prior-'+name))
    shutil.copyfile(PREV/'granny-F-listen.wav',OUT/'granny-F-listen.wav')
    dump(OUT/'accepted.json',{'source':C['prior'],'feedback':'四位角色初步认可；太奶样本4(F)较接近，仍非最终认可；其他不接近；不是正式发布批准','sha256':C['accepted'],'anchor_not_final':C['anchor'],'anchor_listen_sha256':sha(OUT/'granny-F-listen.wav')})
def prepare():
    from huggingface_hub import HfApi,snapshot_download
    old=json.loads((PREV/'source.json').read_text())
    info=HfApi().model_info(C['model'],revision=C['revision'])
    assert info.sha==C['revision'] and info.card_data.to_dict().get('license')==C['license']
    p=Path(snapshot_download(C['model'],revision=C['revision'],allow_patterns=list(old['files'])))
    for name,h in old['files'].items():
        assert sha(p/name)==h,name
    dump(OUT/'source.json',old)
    (OUT/'model-path.txt').write_text(str(p))
def render():
    # Only F and two narrow candidate alternatives; retain rejected raw clips outside blind page.
    files=[('F',OUT/'granny-F.wav')]+[(v,OUT/f'granny-{v}.wav') for v in C['styles'] if (OUT/f'granny-{v}.wav').exists()]
    random.Random(20261210).shuffle(files)
    labels={};blocks=[]
    for i,(v,p) in enumerate(files,1):
        norm=OUT/f'granny-{v}-listen.wav'
        if v=='F':
            assert sha(norm)==json.loads((OUT/'accepted.json').read_text())['anchor_listen_sha256']
        else:
            subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(p),'-af','loudnorm=I=-20:TP=-2:LRA=7','-ar','24000','-ac','1',str(norm)],check=True)
        with wave.open(str(norm),'rb') as w:assert w.getframerate()==24000 and w.getnframes()>0
        labels[str(i)]=v
        data=base64.b64encode(norm.read_bytes()).decode()
        blocks.append(f'<section><h2>样本 {i}</h2><audio controls preload="none" src="data:audio/wav;base64,{data}"></audio></section>')
    dump(OUT/'blind-key.json',labels)
    status='完整三段对照' if len(files)==3 else f'尚未完成：当前仅 {len(files)} 段'
    page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>慈音入心 · 太奶专项</title><style>body{font:16px system-ui;background:#172a36;color:#f4e6cc;max-width:720px;margin:auto;padding:22px}h1,h2{color:#efd294}section{background:#233d49;border:1px solid #8a8061;border-radius:14px;padding:14px;margin:12px 0}audio{width:100%;max-width:440px}</style><h1>慈音入心 · 太奶</h1><p>'+status+'。同一句台词，保留上一轮较接近的样本，并与两个新样本随机对照；不要提前查看答案。</p><p>'+html.escape(C['line'])+'</p><p>请选择最像真实长辈的声音，或全部不满意。完全离线，无自动播放。</p>'+''.join(blocks)+'</html>'
    (OUT/'index.html').write_text(page,encoding='utf-8')
def generate():
    import torch,numpy as np,soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(min(4,os.cpu_count() or 2))
    torch.manual_seed(20261210)
    p=(OUT/'model-path.txt').read_text()
    # No inference network; models were acquired and hashed in prepare.
    original_connect=socket.socket.connect
    def blocked(*args,**kwargs):raise RuntimeError('network disabled during voice generation')
    socket.socket.connect=blocked
    try:
        m=Qwen3TTSModel.from_pretrained(p,device_map='cpu',dtype=torch.float32,attn_implementation='sdpa',local_files_only=True)
        report=[]
        for v,style in C['styles'].items():
            torch.manual_seed(C['seeds'][v])
            t=time.monotonic()
            with torch.inference_mode():
                waves,sr=m.generate_voice_design(text=C['line'],language='Chinese',instruct=style,max_new_tokens=512)
            x=np.asarray(waves[0],dtype=np.float32).reshape(-1)
            assert np.isfinite(x).all() and sr==24000 and .5<=len(x)/sr<=40
            peak=float(np.max(np.abs(x)));rms=float(np.sqrt(np.mean(x*x)))
            assert peak>.01 and rms>.001
            dst=OUT/f'granny-{v}.wav';sf.write(dst,x/max(1.,peak/.95),sr,subtype='PCM_16')
            r={'variant':v,'seed':C['seeds'][v],'text':C['line'],'style':style,'seconds':len(x)/sr,'sample_rate':sr,'peak':peak,'rms':rms,'runtime_seconds':time.monotonic()-t,'sha256':sha(dst)}
            report.append(r);dump(OUT/'generation.json',report);print(r,flush=True)
            render()
        assert len({r['sha256'] for r in report}|set(C['anchor'].values()))==3
        assert all(sha(OUT/n)==h for n,h in (C['accepted']|C['anchor']|C['rejected']).items())
        assert len(json.loads((OUT/'blind-key.json').read_text()))==3
    finally:socket.socket.connect=original_connect
if __name__=='__main__':
    {'preserve':preserve,'prepare':prepare,'generate':generate,'render':render}[sys.argv[1]]()
