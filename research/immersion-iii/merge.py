"""Prove each tested track is reproducible before building a fresh combined candidate."""
import pathlib,subprocess,hashlib,json
P=pathlib.Path('evidence'); sha=lambda x:hashlib.sha256(x).hexdigest()
base=pathlib.Path('_base/G.html').read_bytes();assert sha(base)=='8db4334e233d4cd41f5033279b9fdabe681b0bf22a7a26c961814293af103ffd'
receipt={}
for track in ['coffin','mobile','loading']:
 d=pathlib.Path('_'+track);lock=json.loads((d/'build.json').read_text());r=json.loads((d/'report.json').read_text());data=(d/'G.html').read_bytes()
 assert r['pass'] and not r['errors'] and lock['track']==track and lock['base']==sha(base) and lock['G']==sha(data)
 expected={'coffin':'9ceb985bcdfedc94dfedac12a05e0978d990008cfe701ae260b2d0abc8107c91','mobile':'f05979dcf390bd62d54b5c87e747596545a05941479705b620f808b7ba6a5df7','loading':'5bf0b1455c4eef176c11d1ed2fb889cd3af0c355be4cf06290a2c1933def4e9c'}
 assert lock['G']==expected[track]
 subprocess.run(['python','research/immersion-iii/build.py',track],check=True)
 assert (P/'G.html').read_bytes()==data and (P/'site/preview/night-road/sw.js').read_bytes()==(d/'site/preview/night-road/sw.js').read_bytes()
 receipt[track]={'html':sha(data),'worker':lock['sw'],'pass':True}
subprocess.run(['python','research/immersion-iii/build.py','all'],check=True)
(P/'baseline.html').write_bytes(base)
lock=json.loads((P/'build.json').read_text());lock['inputs']=receipt;(P/'build.json').write_text(json.dumps(lock,indent=2))
