"""A/B actual different speaker IDs, no voice cloning or game integration."""
import urllib.request,tarfile,hashlib,json,math,wave,array,socket
from pathlib import Path
import importlib.metadata as md
import sherpa_onnx
out=Path('multispeaker-evidence');out.mkdir(exist_ok=True)
url='https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-icefall-zh-aishell3.tar.bz2'
archive=Path('aishell3.tar.bz2');urllib.request.urlretrieve(url,archive);assert archive.stat().st_size==31559701
sha=hashlib.sha256(archive.read_bytes()).hexdigest()
# Only extract the exact runtime whitelist, never unpack the entire distribution.
root='vits-icefall-zh-aishell3/'
required={'model.onnx','lexicon.txt','tokens.txt'}
optional={'phone.fst','date.fst','number.fst','README.md','LICENSE','LICENSE.txt','MODEL_CARD'}
with tarfile.open(archive) as t:
 members=t.getmembers()
 selected=[m for m in members if m.name in {root+x for x in required|optional}]
 report={'archive_sha256':sha,'member_count':len(members),'declared_total_bytes':sum(m.size for m in members),'selected':[{ 'name':m.name,'size':m.size,'regular':m.isfile()} for m in selected]}
 (out/'archive-audit.json').write_text(json.dumps(report,indent=2))
 assert len(selected)==len({m.name for m in selected}) and required.issubset({m.name[len(root):] for m in selected})
 assert len(selected)<1000 and sum(m.size for m in selected)<120_000_000 and all(m.isfile() for m in selected)
 t.extractall('voice-model',members=selected,filter='data')
p=Path('voice-model/vits-icefall-zh-aishell3')
files=['model.onnx','lexicon.txt','tokens.txt']
assert all((p/x).is_file() for x in files)
hashes={x:hashlib.sha256((p/x).read_bytes()).hexdigest() for x in files}
(out/'source.json').write_text(json.dumps({'url':url,'asset_id':160855141,'archive_size':archive.stat().st_size,'sha256':sha,'files':hashes,'engine':md.version('sherpa-onnx'),'model_card':'https://huggingface.co/csukuangfj/icefall-tts-aishell3-vits-low-2024-04-06/tree/29953c80423f4c37918217808ecb308c1b9b7196','model_declared_license':'Apache-2.0','dataset':'https://www.openslr.org/93','dataset_declared_license':'Apache-2.0','purpose':'audition only, no distribution of weights'},indent=2))
cfg=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=str(p/'model.onnx'),lexicon=str(p/'lexicon.txt'),tokens=str(p/'tokens.txt')),num_threads=2,debug=False,provider='cpu'),rule_fsts=','.join(str(p/x) for x in ['phone.fst','date.fst','number.fst'] if (p/x).exists()))
assert cfg.validate()
tts=sherpa_onnx.OfflineTts(cfg)
def deny(*args,**kwargs):raise RuntimeError('offline socket denied')
socket.socket.connect=deny;socket.create_connection=deny
line='月亮还在，你的路也还在。'
report=[]
for sid in [10,33,99,21]:
 a=tts.generate(line,sid=sid,speed=1.0);x=list(a.samples);assert len(x)>a.sample_rate and len(x)<a.sample_rate*15
 peak=max(map(abs,x));assert peak>.02
 pcm=array.array('h',[round(v*min(.70/peak,1)*32767) for v in x]);path=out/('speaker-%d.wav'%sid)
 with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(a.sample_rate);w.writeframes(pcm.tobytes())
 report.append({'sid':sid,'text':line,'rate':a.sample_rate,'duration':len(x)/a.sample_rate,'peak':max(map(abs,pcm))/32768,'rms':math.sqrt(sum(v*v for v in pcm)/len(pcm))/32768,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
assert len({r['sha256'] for r in report})==4
(out/'multispeaker-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report)
