"""Isolated voice audition: licensed candidate only; no model is shipped in the game."""
import os, json, hashlib, wave, array, math, socket, importlib.metadata as md
from pathlib import Path
from huggingface_hub import HfApi, hf_hub_download
try:
 from piper import PiperVoice
except ImportError:
 from piper_tts import PiperVoice
out=Path('voice-evidence');out.mkdir(exist_ok=True)
repo='rhasspy/piper-voices';model='zh/zh_CN/chaowen/medium/zh_CN-chaowen-medium.onnx'
info=HfApi().model_info(repo,files_metadata=True);rev=info.sha
card=Path(hf_hub_download(repo,str(Path(model).parent/'MODEL_CARD'),revision=rev)).read_text()
(out/'MODEL_CARD').write_text(card)
(out/'source.json').write_text(json.dumps({'repo':repo,'revision':rev,'model':model,'engine':md.version('piper-tts'),'card':card},ensure_ascii=False,indent=2))
assert 'CC0' in card and 'Unknown' not in card,'dataset license gate'
# Preserve exact model/config bytes hashes; verify LFS hash if published.
paths=[Path(hf_hub_download(repo,p,revision=rev)) for p in [model,model+'.json']]
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
entry=next(x for x in info.siblings if x.rfilename==model)
assert entry.lfs and hashes[paths[0].name]==entry.lfs.sha256,'model content hash mismatch'
voice=PiperVoice.load(paths[0],config_path=paths[1])
# Warm up any auxiliary phonemizer assets once, then disallow new network connections during synthesis.
with wave.open(str(out/'warmup.wav'),'wb') as w:voice.synthesize_wav('月光照亮山间。',w)
def deny(*a,**k):raise RuntimeError('offline synthesis network blocked')
socket.socket.connect=deny;socket.create_connection=deny
lines=json.loads(Path('living/voice-lines.json').read_text())
report=[]
for name,line in lines.items():
 path=out/(name+'.wav')
 with wave.open(str(path),'wb') as w:voice.synthesize_wav(line,w)
 with wave.open(str(path),'rb') as w:
  rate=w.getframerate();n=w.getnframes();a=array.array('h',w.readframes(n))
  assert w.getsampwidth()==2 and n>rate*.6 and n<rate*18 and max(map(abs,a))>100
  report.append({'id':name,'text':line,'duration':n/rate,'rate':rate,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rms':math.sqrt(sum(x*x for x in a)/len(a))/32768,'peak':max(map(abs,a))/32768})
(out/'voice-audit.json').write_text(json.dumps({'revision':rev,'hashes':hashes,'offline_socket_denied':True,'samples':report},ensure_ascii=False,indent=2))
print(report)
