import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
A=pathlib.Path('_joint');R=pathlib.Path('_runtime')
sha=lambda x:hashlib.sha256(x).hexdigest()
b=json.loads((A/'build.json').read_text());r=json.loads((A/'report.json').read_text())
assert len(r['rows'])==30 and not r['errors']
assert all(x['p']['meshes']==518 and x['p']['triangles']==171991 for x in r['rows'])
assert r['offline']['new']['sha']==r['offline']['old']['sha']==b['V']
assert sha((A/'C.html').read_bytes())==b['C']=='a443615ccac3366bbba9fd421b7c2bc845a436634cee9209f47f025fc35b158a'
old=R/'site/preview/night-road';new=A/'site/preview/night-road'
assert sha((old/'index.html').read_bytes())==b['V'] and sha((old/'sw.js').read_bytes())==b['previous_sw']
assert sha((new/'index.html').read_bytes())==b['C'] and sha((new/'sw.js').read_bytes())==b['sw']=='2f82625283bb6d9df66f74557c9b80f332e998a42387691947c2251f2e5c416d'
assert (new/'index.html').read_bytes()==(A/'C.html').read_bytes()
assert (new/'sw.js').read_text().replace(b['C'],b['V'])==(old/'sw.js').read_text()
shutil.copytree(old,E/'live/preview/night-road',dirs_exist_ok=True)
shutil.copytree(new,E/'site/preview/night-road',dirs_exist_ok=True)
shutil.copyfile(A/'C.html',E/'C.html')
shutil.copyfile(A/'build.json',E/'build.json')
(E/'visual-receipt.json').write_text(json.dumps({'joint_artifact':16543633766,'rows':len(r['rows']),'errors':r['errors'],'all_meshes':518,'all_triangles':171991,'old_failure':r['offline'],'visual_evidence_reused':True},indent=2))
