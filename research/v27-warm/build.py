import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
F=pathlib.Path('_base/F.html').read_text();sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(F)=='f60905daf9e5c2ed24d8f47f0db36ac8ea5d667640bad4777b60614da9fcc8fc'
a=F.index('const roadStory=(()=>{');b=F.index('function tick(dt)',a)
old=F[a:b]
new="""const roadStory=(()=>{
 const el=document.getElementById('road-story'),seen=new Set(),history=[],queue=[];
 const lines={lamp:'灯火竟因我而灭……',shrine:'龛中烛火摇落，莫非在避我？',guest:'那道人影，怎会转瞬不见？',gate:'義莊。山路尽头，竟是此处。'};
 // For a living visitor this is an eerie place; for this protagonist it may be a refuge.
 const tender={
  night:{speaker:'旁白',text:'夜路尽头，竟还有人留下灯火。',duration:3.8},
  white:{speaker:'小僵尸',text:'白白的灯……像是给我留的。',duration:3.6},
  home:{speaker:'小僵尸',text:'这里真安静，倒像是能安心睡一觉的地方。',duration:4.0},
  bat:{speaker:'小僵尸',text:'原来是你呀。别怕，我也是借宿的。',duration:3.8},
  register:{speaker:'旁白',text:'此处于他，竟有几分说不出的熟悉。',duration:3.8}
 };
 let active=null,remaining=0,gap=0;
 function add(id){if(seen.has(id))return;seen.add(id);history.push({id,time:elapsed,x,z});queue.push(id);}
 function quiet(){return document.getElementById('hall-clue').hidden;}
 function sync(){el.hidden=!active||paused||(!quiet()&&!!tender[active]);}
 function step(dt){const v=visitors.inspect();if(v.extinguished)add('lamp');if(v.nearShrine)add('shrine');if(v.seen&&v.vanished)add('guest');if(Math.hypot(x-gx,z-gz)<5.5&&z>=gz-5.5)add('gate');
 if(dt>0){
  const h=mortuary.inspect(),[hx,hy,hz]=h.center,inHall=z>=105.82&&z<=112.08&&Math.abs(x-hx)<5.54;
  if(z>=84&&z<93&&Math.abs(x-path(z))<2.6)add('night');
  if(z>=94&&z<105&&Math.hypot(x-gx,z-gz)<5.5)add('white');
  if(inHall)add('home');
  const event=h.extra.scare.events[0];
  if(event&&elapsed-event.at>=1.9&&!h.extra.scare.active&&inHall)add('bat');
  if(h.registerRead&&inHall&&!h.target)add('register');
 }
 if(active&&(!tender[active]||quiet())){
  remaining=Math.max(0,remaining-dt);if(remaining===0){if(tender[active])gap=.65;active=null;}
 }
 if(!active&&gap>0)gap=Math.max(0,gap-dt);
 if(!active&&gap===0&&queue.length){
  const oldIndex=queue.findIndex(k=>!tender[k]),idx=oldIndex>=0?oldIndex:0,next=queue[idx];
  if(!tender[next]||quiet()){
   active=queue.splice(idx,1)[0];const q=tender[active];
   remaining=q?q.duration:3.6;el.textContent=q?q.speaker+' · '+q.text:lines[active];
  }
 }
 sync();
 }
 function reset(){seen.clear();history.length=0;queue.length=0;active=null;remaining=0;gap=0;el.hidden=true;el.textContent='';}
 function inspect(){return {history:history.map(e=>({...e})),queue:[...queue],active,remaining,visible:!el.hidden,text:el.textContent,gate:seen.has('gate'),speaker:active&&tender[active]?tender[active].speaker:null,gap};}
 return {step,reset,inspect,sync};
})();
"""
s=F[:a]+new+F[b:]
p='menu.hidden=!v;mortuary.sync();keys.clear();'
q='menu.hidden=!v;mortuary.sync();roadStory.sync();keys.clear();'
assert s.count(p)==1;s=s.replace(p,q,1)
assert s.replace(q,p,1).replace(new,old,1)==F
(E/'F.html').write_text(F);(E/'W.html').write_text(s)
(E/'warm-build.json').write_text(json.dumps({'F':sha(F),'W':sha(s),'reversible':True,'scope':'shared subtitle queue with five first-visit lines; existing four lines preserved, clue priority and pause visibility; no visual/audio/geometry modification'},ensure_ascii=False,indent=2))
