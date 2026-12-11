import zipfile,pathlib,hashlib,re,json
A=pathlib.Path('_base/G.html').read_bytes();assert hashlib.sha256(A).hexdigest()=='1cf925e875526cd55abac05f8a21515afee076287f353d5c0dfa0bfbc87b6cd9'
s=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',A.decode(),re.I)[-1]
anchors=['function initSound(){','noise.loop=true','windGain.gain.setTargetAtTime','function foot(){','function bell(){','function whinnyPCM(','if(v)audio.suspend();else audio.resume()','master.gain.value=on?0:.18']
assert all(x in s for x in anchors)
assert 'bgmGain' not in s and 'musicGain' not in s
pathlib.Path('evidence').mkdir(exist_ok=True)
pathlib.Path('evidence/source-audit.json').write_text(json.dumps({'sha256':hashlib.sha256(A).hexdigest(),'anchors':anchors,'existing':['wind','foot','bell','crow','whinny','original other cues'],'dedicated_bgm_bus':False},indent=2))
