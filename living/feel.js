// EXPERIENCE FINAL: bounded interaction feedback, no meshes or progression changes.
let feelPose=null,feelTarget='',feelProgress=0,feelTime=0;
function feelRestore(){
 if(!feelPose)return;
 const {v,head,arm,body}=feelPose;
 if(!v.root.isDisposed()){v.head.rotation.x=head;v.arms[0].rotation.x=arm;v.body.rotation.z=body;}
 feelPose=null;
}
function feelDialogue(dt){
 const q=npcDialogue,v=q&&villagers.find(x=>x.id===q.id);
 if(!v||mode!=='playing'||document.hidden){feelRestore();return;}
 if(feelPose?.q!==q){feelRestore();feelPose={q,v,head:v.head.rotation.x,arm:v.arms[0].rotation.x,body:v.body.rotation.z,index:-1,t:0};}
 const s=feelPose;if(s.index!==q.index){s.index=q.index;s.t=0;}
 s.t=Math.min(2,s.t+dt);
 // A gentle nod and open-handed response, using existing transforms only.
 const phase=Math.min(1,s.t/.8),nod=Math.sin(Math.PI*phase),settle=Math.sin(Math.PI*Math.min(1,s.t/1.2));
 v.head.rotation.x=s.head+.13*nod;v.arms[0].rotation.x=s.arm-.18*settle;v.body.rotation.z=s.body+.025*nod;
}
function feelTick(dt){
 feelDialogue(dt);const cue=document.getElementById('interactionCue'),btn=document.getElementById('interact');
 let text='',progress=0,target='';
 if(mode==='playing'&&!npcOpen()&&!loreOpen()&&!ward?.active&&opening<=0&&!document.hidden){
  if(near&&!btn.disabled){target=near.id;text=btn.textContent.trim();progress=1;}
  else if(chapter===3&&forest&&forest.state==='curious'&&forest.index<3){
   target='spirit-wait';text='山灵正在靠近你的心意 · 驻足片刻';progress=Math.min(1,forest.trust/.75);
  }
 }
 if(target!==feelTarget){feelTarget=target;feelTime=0;}else feelTime=Math.min(1,feelTime+dt);
 feelProgress=progress;cue.hidden=!target;
 if(target){if(cue.firstElementChild.textContent!==text)cue.firstElementChild.textContent=text;cue.lastElementChild.style.width=(100*progress)+'%';cue.classList.toggle('ready',progress===1);}
 btn.classList.toggle('feelReady',!!target&&progress===1);
}
function feelInspect(){return {target:feelTarget,progress:feelProgress,dialogue:feelPose?{id:feelPose.v.id,index:feelPose.index,time:feelPose.t,head:feelPose.v.head.rotation.x,arm:feelPose.v.arms[0].rotation.x}:null};}
