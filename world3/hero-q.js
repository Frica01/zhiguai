// Original rounded Jiangshi model, same root, contact plane and animation contract.
function heroModel(x,z,stage){
 const root=group('Jiangshi actor',x,0,z),body=group('hop pivot',0,0,0,root);
 const skin=mat('skin'+stage,['#bdb8de','#d5e3d9','#95cfa7'][stage]),coat=mat('coat'+stage,stage===2?'#36737a':'#405e99'),dark=mat('coat shadow','#303e61'),rim=mat('gold trim','#f1c476'),hat=mat('hat','#333952'),red=mat('red silk','#df6957'),eye=mat('eyes','#273047'),ivory=mat('ivory','#fff2d6'),blush=mat('blush','#e2a0ad');
 const feet=[];
 for(const s of [-1,1]){let f=group('foot',s*.19,.20,0,body);sph('rounded shoe',0,-.09,.11,.34,.22,.48,dark,f,10);sph('soft trouser',0,.24,0,.28,.48,.29,coat,f,8);feet.push(f);}
 sph('rounded robe',0,.86,0,.98,.91,.76,coat,body,14);
 sph('soft hem',0,.48,0,.91,.13,.70,rim,body,12);
 sph('front overlap',0,.86,.35,.17,.63,.11,dark,body,8);
 for(let y of [.68,.89,1.09])sph('frog closure',0,y,.407,.32,.055,.05,rim,body,6);
 sph('collar',0,1.30,0,.59,.22,.51,dark,body,10);
 sph('round head',0,1.75,0,1.04,.96,.88,skin,body,18);
 for(const s of [-1,1]){
  sph('round ear',s*.50,1.72,0,.21,.28,.20,skin,body,10);
  sph('eye',s*.207,1.81,.397,.145,.18,.073,eye,body,10);
  sph('eye shine',s*.207+.023,1.853,.439,.039,.048,.023,ivory,body,8);
  sph('blush',s*.31,1.66,.377,.17,.082,.044,blush,body,8);
  sph('tiny fang',s*.062,1.59,.414,.047,.075,.039,ivory,body,6);
 }
 sph('little nose',0,1.72,.44,.10,.08,.09,skin,body,8);
 sph('smile',0,1.62,.411,.19,.055,.035,eye,body,8);
 sph('soft hat brim',0,2.12,0,1.19,.18,1.06,hat,body,16);
 sph('round hat crown',0,2.21,0,.99,.32,.90,hat,body,16);
 sph('red crown',0,2.31,0,.78,.16,.75,red,body,12);
 sph('hat knob',0,2.44,0,.21,.21,.21,rim,body,10);
 sph('hat badge',0,2.17,.51,.18,.17,.09,rim,body,8);
 const tag=group('talisman',0,2.09,.58,body);box('yellow paper',0,-.24,0,.20,.51,.025,mat('paper','#f5d277'),tag);
 for(let j=0;j<4;j++)box('invented sigil',0,-.10-j*.085,.015,j%2?.08:.13,.025,.01,red,tag);box('sigil spine',0,-.22,.016,.024,.28,.012,red,tag);
 const arms=[];for(const s of [-1,1]){
  let a=group('arm pivot',s*.43,1.20,.04,body);a.rotation.x=.12;
  sph('rounded sleeve',s*.025,0,.31,.35,.36,.71,coat,a,12);
  sph('soft cuff',s*.025,0,.62,.34,.35,.15,rim,a,10);
  sph('rounded mitten',s*.025,0,.76,.25,.24,.29,skin,a,12);arms.push(a);
 }
 const disc=cyl('contact shadow',0,.012,0,.92,.92,.014,mat('contact','#222b3d'),root,20);shadow.removeShadowCaster(disc);disc.receiveShadows=false;
 return {root,body,arms,feet,tag,disc};
}
