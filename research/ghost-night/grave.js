// Three original spectral portraits, not borrowed people or film stills.
const ghostPortrait=(()=>{
 const panel=document.createElement('aside');panel.id='ghost-portrait';panel.hidden=true;panel.setAttribute('role','status');
 panel.style.cssText='position:absolute;z-index:5;left:50%;bottom:16%;transform:translateX(-50%);width:min(350px,76%);box-sizing:border-box;padding:8px 12px 8px 8px;display:flex;align-items:center;gap:10px;border:1px solid #657b7980;border-radius:12px;background:linear-gradient(105deg,#112226ec,#10171deb);color:#e0e6d8;pointer-events:none;box-shadow:0 0 22px #0008;font:16px/1.5 serif;opacity:0';
 const pic=document.createElement('div');pic.style.cssText='width:74px;height:88px;flex:none;';const txt=document.createElement('div'),name=document.createElement('strong'),reply=document.createElement('div');
 name.style.cssText='font-size:12px;color:#a1b7ae;letter-spacing:2px';txt.append(name,reply);panel.append(pic,txt);document.getElementById('mobile-stage').append(panel);
 let until=0,id=null;
 function face(k){
 const i=[0,5,10].indexOf(k),head=['M20 43Q12 13 32 7Q58 0 65 29L60 55L52 42L22 46Z','M15 35Q14 6 40 8Q66 4 68 36L61 49L54 29L22 28L20 49Z','M16 35L18 18L27 8L56 7L66 21L66 38L57 31L24 30Z'][i];
 const beard=['M33 66Q40 73 47 66L40 82Z','M31 62Q40 68 49 62L48 81L40 87L32 81Z','M27 61Q40 69 53 61L48 78L40 83L32 78Z'][i];
 return '<svg viewBox="0 0 80 96" width="100%" height="100%" aria-hidden="true"><defs><radialGradient id="mist'+i+'"><stop stop-color="#b8d4c6" stop-opacity=".34"/><stop offset="1" stop-color="#60847b" stop-opacity="0"/></radialGradient><linearGradient id="face'+i+'" x2=".8" y2="1"><stop stop-color="#d4dfca"/><stop offset="1" stop-color="#627b76"/></linearGradient></defs><ellipse cx="40" cy="47" rx="39" ry="47" fill="url(#mist'+i+')"/><path d="M4 94Q12 76 28 71L52 71Q68 76 76 94" fill="#4b6767" opacity=".8"/><path d="'+head+'" fill="#253b40"/><path d="M22 32Q40 20 58 32L57 51Q55 65 40 73Q25 66 23 52Z" fill="url(#face'+i+')"/><path d="M24 40Q30 36 35 40M45 40Q51 36 56 40M26 47Q30 49 34 46M46 46Q50 49 54 47M39 43L36 55L43 55M33 62Q40 59 47 62" stroke="#344c49" fill="none" stroke-width="1.6" stroke-linecap="round"/><path d="'+beard+'" fill="#3e5353" opacity=".75"/><path d="M14 79Q40 89 66 79" fill="none" stroke="#9bbeb0" opacity=".25" stroke-width="3"/></svg>';
 }
 function hide(){panel.hidden=true;panel.style.display='none';panel.style.opacity='0';id=null;}
 hide();
 function show(g,t){id=g.id;until=elapsed+4.2;pic.innerHTML=face(id);name.textContent=g.name.replace('之墓','')+' · 墓中人';reply.textContent=t;panel.hidden=false;panel.style.display='flex';panel.style.opacity='1';}
 function sync(){if(id===null)return;if(!graveActive||graveActive.id!==id||paused||resting||elapsed>=until){hide();return;}panel.style.opacity=String(Math.min(1,(until-elapsed)/.6));}
 function inspect(){return {id,visible:!panel.hidden,text:reply.textContent,name:name.textContent,svg:pic.innerHTML,until,opacity:panel.style.opacity,bounds:panel.getBoundingClientRect().toJSON()};}
 return {show,hide,sync,inspect};
})();