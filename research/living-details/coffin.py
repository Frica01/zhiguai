
def patch(s,replace):
 s=replace(s,"const inkred=mat('weathered red ink line','#aa292c');inkred.emissiveColor=C('#6f191c');inkred.disableLighting=true;","const inkred=mat('weathered red ink line','#62302b');inkred.emissiveColor=C('#241411');inkred.disableLighting=false;")
 s=replace(s,".011,.011,inkred,6",".007,.007,inkred,6")
 # There are two dense cord call sites.
 assert s.count(".009,.009,inkred,6")==2
 s=s.replace(".009,.009,inkred,6",".006,.006,inkred,6")
 s=replace(s,"return {inspect,interact,sync,reset,step,startlePCM};","return {inspect,interact,sync,reset,step,startlePCM,restBed:()=>({x:open.x,y:open.y,z:open.z,shift:open.shift,proxy:{...open.proxy}})};")
 s=replace(s,"<button id=\"hall-inspect\" hidden>","""<button id="coffin-rest" hidden style="position:absolute;right:12px;bottom:162px;z-index:3;min-height:44px">睡一會</button><div id="coffin-dream" hidden style="position:absolute;inset:0;background:linear-gradient(0deg,#10151bc9,#171b2230);z-index:4;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding:25px;gap:8px"><p>棺中三尺，勝過風餐露宿。</p><button id="coffin-wake">起身</button></div><button id="hall-inspect" hidden>""")
 s=replace(s,"function tick(dt){if(!running||paused)return;","""const restButton=document.getElementById('coffin-rest'),dream=document.getElementById('coffin-dream');let resting=false,restMode='first',restCount=0,restBefore=null;
function restNear(){const q=mortuary.restBed();return Math.hypot(x-q.x,z-q.z)<2.05&&allowed(x,z)&&z<q.z+1.7;}
function restSync(){restButton.hidden=!running||paused||resting||!restNear();}
function wakeRest(){if(!resting)return;resting=false;dream.hidden=true;perspective.set(restMode==='third');releaseInputs();tick(0);}
restButton.onclick=()=>{if(!running||paused||resting||!restNear())return;const q=mortuary.restBed();restBefore={x,z,yaw,pitch,steps};restMode=perspective.inspect().mode;resting=true;restCount++;releaseInputs();perspective.set(false);rig.setEnabled(false);cam.position.set(q.x-.23,q.y+.24,q.z-.55);cam.rotation.set(-1.25,0,0);dream.hidden=false;restSync();};
document.getElementById('coffin-wake').onclick=wakeRest;
function tick(dt){if(!running||paused||resting)return;""")
 s=replace(s,"perspective.apply(hop)}","perspective.apply(hop);restSync()}")
 s=replace(s,"function setPause(v){paused=v;","function setPause(v){if(resting)wakeRest();paused=v;restSync();")
 s=replace(s,"festival.reset();setPause(false);","festival.reset();restCount=0;restBefore=null;setPause(false);")
 s=replace(s,"window.qa={moundBudget:","window.qa={coffinRest:()=>({resting,count:restCount,before:restBefore,near:restNear(),bed:mortuary.restBed(),camera:cam.position.asArray()}),moundBudget:")
 return s
