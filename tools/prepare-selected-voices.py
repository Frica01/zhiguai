"""Recover only the human-selected WAVs. No synthesis, encoding, external model or network."""
import array,base64,hashlib,io,json,math,shutil,wave,zipfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'living/selected-voices.json').read_text(encoding='utf-8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def readj(p):return json.loads(p.read_text(encoding='utf-8'))
pack=readj(ROOT/'living/voice-pack.json');before={k:v for k,v in pack.items() if k.startswith('narration')}
assert len(before)==4
out=ROOT/'selected-voice-assets';out.mkdir(exist_ok=True)
runtime={};report={}
sources={k:ROOT/'voice-inputs'/k for k in C['sources']}
model=[readj(p/'source.json') for p in sources.values()]
assert model[0]==model[1] and len(model[0]['files'])==C['model_files']
assert all(model[0][k]==C[k] for k in ['model','revision','license'])
keys={k:readj(p/'blind-key.json') for k,p in sources.items()}
for k,r in C['roles'].items():
    src='granny' if k=='granny' else 'ensemble';p=sources[src]
    key=str(r['sample']) if k=='granny' else f'{k}-{r["sample"]}'
    assert keys[src][key]==r['variant'],(k,key)
    name=f'{k}-{r["variant"]}'
    raw=(p/(name+'.wav')).read_bytes();listen=(p/(name+'-listen.wav')).read_bytes()
    assert sha(raw)==r['raw'] and sha(listen)==r['listen'],k
    if k in pack:assert pack[k]['text']==r['line']
    stats={}
    for kind,data in [('raw',raw),('listen',listen)]:
        with wave.open(io.BytesIO(data),'rb') as w:
            assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(24000,1,2)
            duration=w.getnframes()/24000;assert abs(duration-r['duration'])<1e-6
            samples=array.array('h',w.readframes(w.getnframes()))
        if sys.byteorder!='little':samples.byteswap()
        peak=max(map(abs,samples))/32768;rms=math.sqrt(sum(x*x for x in samples)/len(samples))/32768
        assert .01<peak<.9 and rms>.001
        stats[kind]={'sha256':sha(data),'duration':duration,'peak':peak,'rms':rms}
        (out/(name+('-listen' if kind=='listen' else '')+'.wav')).write_bytes(data)
    runtime[k]={'text':r['line'],'duration':r['duration'],'wav':base64.b64encode(listen).decode('ascii'),'sha256':r['listen'],'original_sha256':r['raw'],'peak':stats['listen']['peak'],'rms':stats['listen']['rms'],'variant':r['variant']}
    report[k]=stats
assert {k:v for k,v in pack.items() if k.startswith('narration')}==before
(out/'source.json').write_text(json.dumps(model[0],indent=2))
(out/'selection.json').write_text(json.dumps(C,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'blind-keys.json').write_text(json.dumps(keys,indent=2))
(ROOT/'living/voice-selected-runtime.json').write_text(json.dumps(runtime,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(ROOT/'evidence').mkdir(exist_ok=True)
(ROOT/'evidence/selected-voice-integrity.json').write_text(json.dumps({'roles':report,'narration_sha256':{k:v['sha256'] for k,v in before.items()},'model':model[0],'selection':C},ensure_ascii=False,indent=2),encoding='utf-8')
print('Five selected raw/listen WAV pairs verified; untouched original narrator pack.')
