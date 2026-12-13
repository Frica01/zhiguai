import pathlib,hashlib,json,subprocess,re
P=pathlib.Path('evidence');sha=lambda b:hashlib.sha256(b).hexdigest()
base=pathlib.Path('_base/G.html').read_bytes();assert sha(base)=='44b004a02c50853284998184a3767af20877a56c19052ed53e2e0f4c137c3273'
expected={"hero":[16647489905,49049103212,"37bc217aa71af3fc59d0491d619e98bc4dd2b9895310108b0e0acf9fa647f939"],"horse":[16627201797,48998417266,"7a5bc26ea9a036149a252ec9ded0dd80719156c520cf6dbfea16d018fc8af87b"],"grave":[16626164603,48998417266,"59225fde3ca0c7e52b6cfefb09c5bafc1f78579c52efb0036507d8d9b42ad0de"],"parade":[16648810573,49048647954,"ca4704c8a335a05d945df5fcd4180623b38b73a7ba27d9b38d89567c1ae9cecb"],"environment":[16648403691,49049302076,"d51371ed86a5d8506fc44a590a96836599b7d0f66ed10cea1d6990d012ee8846"]}
receipt={}
for track,(aid,run,h) in expected.items():
 d=pathlib.Path('_'+track);b=json.loads((d/'build.json').read_text());r=json.loads((d/('hero-report.json' if track=='hero' else 'ghost-report.json')).read_text())
 assert r['pass'] and not r['errors'] and b['track']==track and b['base']==sha(base) and b['G']==b['C']==sha((d/'G.html').read_bytes())==h
 assert sha((d/'site/preview/night-road/sw.js').read_bytes())==b['sw'] and (d/'site/preview/night-road/index.html').read_bytes()==(d/'G.html').read_bytes()
 subprocess.run(['python','research/ghost-night/build.py',track],check=True)
 assert (P/'G.html').read_bytes()==(d/'G.html').read_bytes() and (P/'site/preview/night-road/sw.js').read_bytes()==(d/'site/preview/night-road/sw.js').read_bytes()
 if track=='hero':assert (P/'hero-portrait.jpg').read_bytes()==(d/'hero-portrait.jpg').read_bytes()
 receipt[track]={'artifact':aid,'run':run,'G':h,'sw':b['sw']}
subprocess.run(['python','research/ghost-night/build.py','all'],check=True)
b=json.loads((P/'build.json').read_text());assert b['track']=='all' and set(b['meta'])=={'hero'} and b['engine_unchanged'] and b['audio_unchanged']
assert sha((P/'hero-portrait.jpg').read_bytes())==b['meta']['hero']['portrait_sha']
b['inputs']=receipt;b['expected_triangles']=171970;(P/'build.json').write_text(json.dumps(b,indent=2))
