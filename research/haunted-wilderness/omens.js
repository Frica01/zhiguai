// Optional scene-local encounter. No save, quest, reward, collision, voice or new geometry.
// Dwell beside a naturally existing wisp; the existing flock supplies the second beat.
function omenStep(q,dt,r){
 if(!q.omen)q.omen={phase:'unseen',dwell:0,age:0,index:-1,flights:0,completed:0,signals:[],pending:null};
 const o=q.omen,ws=ecology?.wisps||[];
 if(!ws.length)return;
 function signal(phase,text){
  o.phase=phase;o.age=0;o.dwell=0;o.signals.push(phase);o.pending=text;
 }
 const distance=w=>Math.hypot(r.position.x-w.x,r.position.z-w.z);
 if(o.phase==='unseen'){
  const index=ws.reduce((a,w,i)=>a<0||distance(w)<distance(ws[a])?i:a,-1);
  const close=index>=0&&distance(ws[index])<2.15;
  if(!moving&&close){if(o.index!==index)o.dwell=0;o.index=index;o.dwell+=dt;}
  else{o.dwell=0;o.index=-1;}
  if(o.dwell>=1.35){o.flights=q.flights;signal('wisp','青光停了一瞬，仿佛正在等你。');}
 }else{
  o.age+=dt;
  if(o.phase==='wisp'&&q.flights>o.flights)signal('crow','枯枝忽动，寒鸦掠过月色。');
  else if(o.phase==='crow'&&Math.hypot(r.position.x-q.guardian.root.position.x,r.position.z-q.guardian.root.position.z)<2.15&&!moving){
   o.dwell+=dt;
   if(o.dwell>=.85){o.completed=1;signal('quiet','镇墓兽仍在原处。方才的一切，当真只是夜风？');}
  }else if(o.phase==='crow')o.dwell=0;
 }
 // Only a brief response of the selected existing light; no relocation of interaction anchors.
 if(o.phase==='wisp'&&o.index>=0&&o.age<3.2){
  const w=ws[o.index],u=Math.min(1,o.age/.55)*Math.min(1,(3.2-o.age)/.65);
  w.m.position.y+=.18*u;
  w.m.visibility=Math.min(1,w.m.visibility+.55*u);
  w.m.scaling.scaleInPlace(1+.7*u);
 }
 if(o.pending&&notice<=0){tell(o.pending);o.pending=null;}
}
function omenInspect(q){const o=q.omen;return o?{phase:o.phase,dwell:o.dwell,age:o.age,index:o.index,flights:o.flights,completed:o.completed,signals:o.signals.slice(),pending:!!o.pending}:null;}
