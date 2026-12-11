import pathlib,json,hashlib,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
src=pathlib.Path('_exact');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src/'F.html')=='b67fc0799db572c3ed60c6c2770b8a46cbcc52f74a9900c4f9b5fbd6f36b465f'
assert sha(src/'J.html')=='6541f80ee0dfdfec6ac7ca2efa36b81b676f5b98ec62887c61d2b064f3819502'
r=json.loads((src/'ivory-report.json').read_text());assert len(r['motion'])==64 and not r['errors']
for n in ('F.html','J.html','ivory-build.json'):shutil.copyfile(src/n,E/n)
