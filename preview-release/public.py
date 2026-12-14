"""Read-only byte gate, including entire previously published site before deployment."""
import hashlib,json,pathlib,sys,time,urllib.request,urllib.parse
R=pathlib.Path.cwd();E=R/'preview-evidence';mode=sys.argv[1]
P=json.loads((E/('previous-publication-lock.json' if mode=='before' else 'publication-lock.json')).read_text())
base='https://frica01.github.io/zhiguai/'
expected=P['files'];paths={k:v for k,v in expected.items() if not k.endswith('.nojekyll')}
for route in ['','preview/','preview/moon/','preview/paper/','preview/night-road/','preview/graphics/']:
 if route+'index.html' in expected: paths[route]=expected[route+'index.html']
attempts=[];deadline=time.monotonic()+(420 if mode=='after' else 60)
while True:
 rows=[]
 for path,h in paths.items():
  row={'path':path,'expected':h}
  try:
   req=urllib.request.Request(base+path,headers={'User-Agent':'ZHIGUAI-preview-byte-gate/2','Accept-Encoding':'identity','Cache-Control':'no-cache'})
   with urllib.request.urlopen(req,timeout=12) as res:
    raw=res.read();u=urllib.parse.urlparse(res.url)
    row.update(status=res.status,url=res.url,sha256=hashlib.sha256(raw).hexdigest(),size=len(raw))
    row['pass']=res.status==200 and u.scheme=='https' and u.hostname in ('frica01.github.io','www.frica01.cn','frica01.cn') and u.path=='/zhiguai/'+path and row['sha256']==h
  except Exception as e:row.update(error=str(e),**{'pass':False})
  rows.append(row)
 ok=all(r['pass'] for r in rows);attempts.append({'rows':rows,'pass':ok})
 (E/('public-'+mode+'.json')).write_text(json.dumps({'base':base,'attempts':attempts,'pass':ok},indent=2))
 print(json.dumps({'mode':mode,'pass':ok,'count':len(rows),'mismatches':[r for r in rows if not r['pass']]}),flush=True)
 if ok:break
 if time.monotonic()>=deadline:raise SystemExit('Public bytes not verified; do not report release')
 time.sleep(15)
