import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
A=pathlib.Path('_prior');b=json.loads((A/'build.json').read_text());r=json.loads((A/'migration-report.json').read_text())
assert r['origin']['stopped'] and r['offline']['response_committed'] and not r['errors']
assert r['offline']['new']['active']=='activated' and len(r['offline']['new']['entries'])==1 and r['offline']['new']['entries'][0]['sha']==b['C']
src=A/'site/preview/night-road'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src/'index.html')==b['C']=='a443615ccac3366bbba9fd421b7c2bc845a436634cee9209f47f025fc35b158a'
assert sha(src/'sw.js')==b['sw']=='2f82625283bb6d9df66f74557c9b80f332e998a42387691947c2251f2e5c416d'
shutil.copytree(src,E/'live/preview/night-road',dirs_exist_ok=True)
shutil.copyfile(A/'build.json',E/'build.json')
(E/'prior-receipt.json').write_text(json.dumps({'artifact':16546138320,'migration':r['offline']['new'],'origin':r['origin'],'prior_offline_committed':True},indent=2))
