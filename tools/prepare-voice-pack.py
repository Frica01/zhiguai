"""Reprocess the exact audited audition. No model/network needed after artifact retrieval."""
import json,hashlib,wave,array,math,subprocess,tempfile,base64
from pathlib import Path
src=Path('voice-source');out=Path('evidence');out.mkdir(exist_ok=True)
original={
'earth':'51d1787a5df136be852152cdda9f1db74ed5eb16c19a2d667b697244225e3266',
'granny':'79a926656f35b10b1627c4bd3ed5b1b59e7bd00fa1fad4543373ec889eee1811',
'watch':'3fe9e201b9ff37922612a4c566e90c522ca0609b7d00b1a18d282a3ef36ea9c9',
'guardian':'6f250dce5845011cd6592c52ee16edb12ecb7ff3413760c6a4f707d0d4e9e633',
'narration1':'1535c1f9ee40e93bf33c839f7a3c27df47fae84d037b215a6dd2bfb2efe59b73',
'narration2':'f6a7aa45e77016d34741fcb553d6818ab69c14a1425659b24755566a94085ff7',
'narration3':'23e5629e224f208c5abf81fee0f3cb8dd4837a8801c8d40b873d845a68b583bb',
'narration4':'a706ab904a80674cdbe20698dde6a919129d095472c33ea24dee163608fca450'}
source=json.loads((src/'source.json').read_text());assert source['revision']=='7e394cbe8861b97c4b4bccbae60f2ce57dcd916f'
card=(src/'MODEL_CARD').read_text();assert 'CC0' in card and 'hifi_tts_92' in card and 'Cori Samuel' in card
lines=json.loads(Path('living/voice-lines.json').read_text())
profiles={'earth':(.88,.91,3600,110),'granny':(1.07,.94,4700,100),'watch':(.96,1.06,5200,120),'guardian':(.78,1.17,4200,85),**{f'narration{i}':(.97,.94,4800,95) for i in range(1,5)}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pcm(p):
 with wave.open(str(p),'rb') as w:
  assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,22050)
  return array.array('h',w.readframes(w.getnframes()))
def stats(a):return math.sqrt(sum(x*x for x in a)/len(a))/32768,max(map(abs,a))/32768
def ff(*args):subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
pack={};report=[]
with tempfile.TemporaryDirectory() as td:
 for id,(pitch,tempo,lp,hp) in profiles.items():
  inp=src/(id+'.wav');assert sha(inp)==original[id]
  raw=Path(td)/(id+'-raw.wav');wav=out/(id+'-profile.wav');mp3=out/(id+'-profile.mp3');decoded=Path(td)/(id+'-decoded.wav')
  af=f'asetrate={round(22050*pitch)},aresample=22050,atempo={tempo/pitch:.8f},highpass=f={hp},lowpass=f={lp},acompressor=threshold=0.16:ratio=2.3:attack=8:release=85'
  ff('-i',inp,'-af',af,'-ac',1,'-ar',22050,raw);a=pcm(raw);r,p=stats(a);gain=min(.115/r,.66/p);a=array.array('h',[round(v*gain) for v in a])
  with wave.open(str(wav),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(22050);w.writeframes(a.tobytes())
  ff('-i',wav,'-c:a','libmp3lame','-b:a','32k','-map_metadata','-1',mp3);ff('-i',mp3,'-ac',1,'-ar',22050,decoded)
  a=pcm(decoded);r,p=stats(a);assert .035<r<.18 and p<.9
  entry={'text':lines[id],'duration':len(a)/22050,'sha256':sha(mp3),'original_sha256':original[id],'pitch':pitch,'tempo':tempo,'rms':r,'peak':p}
  report.append({'id':id,**entry});pack[id]={**entry,'mp3':base64.b64encode(mp3.read_bytes()).decode()}
p=Path('living/voice-pack.json');p.write_text(json.dumps(pack,ensure_ascii=False,separators=(',',':'))+'\n');(out/'voice-pack.json').write_bytes(p.read_bytes())
(out/'voice-profile-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
# Deterministic transport of the verified, public game audio to a permanent Git blob via the connector.
encoded=base64.b64encode(p.read_bytes()).decode()
print('VOICEPACK_SHA256='+sha(p))
for i in range(0,len(encoded),2048): print('VOICEPACK_CHUNK %04d %s'%(i//2048,encoded[i:i+2048]))
