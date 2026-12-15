import pathlib,re,gzip,base64,hashlib,json,os,subprocess,urllib.request,concurrent.futures
R=pathlib.Path.cwd();E=R/'preview-evidence';site=R/'_site';site.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
P=json.loads((R/'_previous_public/publication-lock.json').read_text())
assert P['release']['publisher']=='a327692423948715c7fb24206017382b92db13dd'
assert json.loads((R/'_previous_public/public-after.json').read_text())['pass']
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
prior=P['files']
def restore(item):
 n,h=item
 assert not pathlib.PurePosixPath(n).is_absolute() and '..' not in pathlib.PurePosixPath(n).parts
 if n.endswith('.nojekyll') and h==sha(b''): data=b''
 else:
  with urllib.request.urlopen('https://frica01.github.io/zhiguai/'+n,timeout=25) as res: data=res.read()
 assert sha(data)==h,n
 dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(restore,prior.items()))
(E/'previous-publication-lock.json').write_text(json.dumps(P))
parts=sorted((R/'return-x/source').glob('part-*.txt'))
assert len(parts)==19
b=b''.join(p.read_bytes() for p in parts)+b'\n'
assert len(b)==18599206 and sha(b)=='9f9a951af38f61bce16b9ae4c628d7ec37d88e87573d00757adf178473aca5ba'
s=b.decode();matches=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(matches)==7
scene=gzip.decompress(base64.b64decode(matches[3][2])).decode();game=gzip.decompress(base64.b64decode(matches[4][2])).decode()
scan=json.loads(re.search(r'const r8Data=(\{.*?\});const r8Images',scene,re.S)[1])
expected={
'Rock064Color':'36004663a3ca91346591b51bb0e4f5803badec92560d64bcd030b2322333b813',
'Rock064NormalGL':'b732423f45bc323337d6569c3da99f6eae9da44efdda12db448ad6ca151ddd2c',
'Rock064Roughness':'6b9b3263b8e3f22ea53dc0728b6741c4924ee9e07ecc0c8909481644202851db',
'Ground086Color':'1c0db4a9e0552a985747015cd6e886458e7bd40e90b04ca705764753cd1f1c77',
'Ground086NormalGL':'252c215b63327adddecf8d9a0f3354424740a149682e12a79c4b76974421c8cb',
'Ground086Roughness':'3fd0d869db817014039d5c53b322249779ebce3b2e3ae0ea3ec1a67e862bde0e'}
assert {k:sha(base64.b64decode(v)) for k,v in scan.items()}==expected
changes=[]
def rep(a,b):
 global scene
 assert scene.count(a)==1,(a[:100],scene.count(a));scene=scene.replace(a,b);changes.append(a[:90])
rep('const returnRoad=(()=>{','const returnX=!new URLSearchParams(location.search).has("return8");const returnRoad=(()=>{')
rep('const broad=i===10||i===16,scale=h/(broad?7.022:7.0818),w=scale*.76,rot=i*2.39996;','const broad=i===10||i===16||(returnX&&i===5),scale=h/(broad?7.022:7.0818),w=scale*(returnX?(.77+.08*Math.sin(i*2.39996)):.76),rot=i*2.39996;')
rep('const full=(j%3!==1&&(j>=18||j===9||j===12))||j===10||j===16;','const full=(j%3!==1&&(j>=18||j===9||j===12))||j===10||j===16||(returnX&&[2,5,8,11].includes(j));')
rep('if(rockCount++%3===0)art.boulder(detail,x,y,z,s,rockCount);','if(rockCount++%3===0||(returnX&&Math.abs(x-R.center(z))<5.2))art.boulder(detail,x,y,z,s,rockCount);')
rep('function crown(parent,x,y,z,h,i){','''if(returnX){const p=rock.attributes.position,n=rock.attributes.normal,c=[];for(let i=0;i<p.count;i++){const up=Math.max(0,n.getY(i)),h=Math.max(0,Math.min(1,(p.getY(i)+.3)/2.2)),patch=.55+.45*Math.sin(p.getX(i)*8.1+p.getZ(i)*5.2)*Math.cos(p.getY(i)*5.9);const a=up*up*h*patch*.55;c.push(1-a*.43,1-a*.18,1-a*.55);}rock.setAttribute('color',new T.Float32BufferAttribute(c,3));rockM.vertexColors=true;}\n function crown(parent,x,y,z,h,i){''')
rep('normalScale:new T.Vector2(.32,.32),roughnessMap:art.ga','normalScale:new T.Vector2(returnX?.46:.32,returnX?.46:.32),roughnessMap:art.ga')
rep('const s=.065+(i%3)*.01;obj(parent,fern','const s=(.065+(i%3)*.01)*(returnX?1.35:1);obj(parent,fern')
rep('box(0,-.56,0,.035,.18,.035,spent,pivot);','box(0,-.56,0,.035,.18,.035,spent,pivot);const lanternLight=new T.PointLight("#ffba78",returnX?6:0,5,2);lanternLight.position.set(0,-.30,0);if(returnX)pivot.add(lanternLight);')
rep('lamp.material=extinguished?spent:paper;','lamp.material=extinguished?spent:paper;if(returnX)lanternLight.intensity=extinguished?0:6;')
assert game.count('window.hallEvidence={')==1
game=game.replace('window.hallEvidence={','''window.hallEvidence={artAt:(p,t)=>{R.heroPose({x,y:groundAt(x,z),z,yaw,visible:false,active:false,phase:0});R.setView(p,t);R.render(2);return R.stat();},roadCenter:z=>returnRoad.center(z),roadGround:(x,z)=>returnRoad.ground(x,z),''')
for i,t in reversed([(3,scene),(4,game)]):
 m=matches[i];enc=base64.b64encode(gzip.compress(t.encode(),compresslevel=6,mtime=0)).decode();s=s[:m.start(2)]+enc+s[m.end(2):]
s=s.replace('华夏志怪 · 山野入画','华夏志怪 · 山水入魂').replace('RETURN VII<br>山野入画','RETURN X<br>山水入魂').replace('<title>华夏志怪 · 尸行有路</title>','<title>华夏志怪 · 山水入魂</title>')
dest=site/'preview/return-x';dest.mkdir()
(dest/'index.html').write_text(s)
for name,code in [('scene',scene),('controller',game)]:
 p=R/(name+'-check.js');p.write_text(code);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
receipt={'original_bytes':len(b),'original_sha256':sha(b),'candidate_bytes':len(s.encode()),'candidate_sha256':sha(s.encode()),'scan_map_sha256':expected,'source_licenses':{'ambientCG':'CC0; archived source maps Rock064 and Ground086','Quaternius':'CC0 Stylized Nature MegaKit, mature tree and rock models; historical audit','Poly Haven':'CC0 Tree Stump 01 by Rob Tuytel; historical audit'},'patches':changes,'engine':'Three.js R180','geometry_note':'reused mature stylized rock mesh with actual scanned textures, not a photogrammetry rock mesh; stump is photographic model'}
(E/'X-build.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
(dest/'credits.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
hub=site/'preview/index.html';h=hub.read_text();assert h.count('</main>')==1 and 'return-x/' not in h
hub.write_text(h.replace('</main>','<a id="return-x-preview" href="return-x/"><strong>山水入魂 · RETURN X · Three.js</strong><span>真实扫描材质、成熟古树、古道与义庄 · 独立试玩</span></a></main>'))
release=dict(P['release']);release.update(publisher=os.environ['GITHUB_SHA'],previous_publisher=P['release']['publisher'],return_x='mountains-with-soul',return_x_sha256=receipt['candidate_sha256'],return_x_original_sha256=sha(b))
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)-set(prior)=={'preview/return-x/index.html','preview/return-x/credits.json'}
assert not set(prior)-set(files)
assert {k for k in prior if files[k]!=prior[k]}=={'preview/index.html','preview/release.json'}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:v for k,v in prior.items() if files[k]==v}},indent=2))
print(json.dumps(receipt,ensure_ascii=False))
