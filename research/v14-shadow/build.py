import pathlib,hashlib,json,shutil
out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
source=pathlib.Path('_accepted/M.html')
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
s=source.read_text();assert sha(s)=='b4e7a6462e2c97beea4d588279259fde42e9b3a3b513b87a86bdd7bf3c832ef7'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch('let third=false,camDistance=0,obstructed=false,viewPitch=0;root.setEnabled(false);',"""let third=false,camDistance=0,obstructed=false,viewPitch=0;root.setEnabled(false);
 // Native directional shadow: one real animated caster, original terrain receiver only.
 const shadowLightRest=moonlight.position.clone(),shadowDirection=moonlight.direction.normalizeToNew();
 moonlight.shadowFrustumSize=6.5;moonlight.shadowMinZ=.1;moonlight.shadowMaxZ=14;
 const moonShadow=new B.ShadowGenerator(512,moonlight),shadowMap=moonShadow.getShadowMap();
 moonShadow.usePercentageCloserFiltering=true;moonShadow.filteringQuality=B.ShadowGenerator.QUALITY_LOW;
 moonShadow.bias=.0005;moonShadow.normalBias=.02;moonShadow.setDarkness(.25);
 let shadowWanted=true,shadowActive=false,shadowPasses=0;
 shadowMap.renderList=[];shadowMap.refreshRate=0;
 shadowMap.onAfterRenderObservable.add(()=>{shadowPasses++});
 function syncShadow(visible){
  const enabled=visible&&shadowWanted;
  if(enabled!==shadowActive){shadowActive=enabled;ground.receiveShadows=enabled;shadowMap.renderList=enabled?[l2]:[];shadowMap.refreshRate=enabled?1:0;shadowMap.resetRefreshCounter();}
  if(enabled){moonlight.position.copyFrom(root.position.subtract(shadowDirection.scale(6)));}else moonlight.position.copyFrom(shadowLightRest);
 }
 function shadowInfo(){return {active:shadowActive,wanted:shadowWanted,receiver:ground.receiveShadows,casters:shadowMap.renderList.map(m=>m.name),size:shadowMap.getSize(),passes:shadowPasses,light:moonlight.position.asArray(),direction:moonlight.direction.asArray(),filter:moonShadow.filter,darkness:moonShadow.darkness,ready:scene.isReady()};}
 """)
patch('if(camDistance<1.32){animateL2({active:false,phase:0});','if(camDistance<1.32){syncShadow(false);animateL2({active:false,phase:0});')
patch('root.setEnabled(true);rig.setEnabled(false);animateL2(gait.inspect());','root.setEnabled(true);rig.setEnabled(false);animateL2(gait.inspect());syncShadow(true);')
patch('function set(v){sway(0);','function set(v){syncShadow(false);sway(0);')
patch('return {apply,set,toggle:()=>set(!third),inspect};','return {apply,set,toggle:()=>set(!third),inspect,shadowInfo,shadowTest:v=>{shadowWanted=!!v;syncShadow(third&&root.isEnabled()&&camDistance>=1.32);}};')
patch('perspective:()=>perspective.inspect(),gait:','perspective:()=>perspective.inspect(),shadow:()=>perspective.shadowInfo(),shadowTest:v=>perspective.shadowTest(v),gait:')
patch('V0.13 · 尸行有形 · 衣袍动态实验','V0.14 · 如影随形 · 月光投影实验')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1,b[:80]
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(source.read_text())
shutil.copyfile(source,out/'M.html');(out/'H.html').write_text(s)
(out/'shadow-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'shadow_map':512,'caster':'actual L2 animated mesh','receiver':'original terrain','frustum_m':6.5,'scope':'third person local directional shadow, not world lighting rebuild','reversible':True},indent=2))
