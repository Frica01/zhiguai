const heroBook=(()=>{
 const panel=document.getElementById('hero-book'),mainMenu=document.getElementById('menu-main'),entry=document.getElementById('hero-info'),close=document.getElementById('hero-close'),photo=document.getElementById('hero-photo');
 function open(){return !panel.hidden;}
 function show(){if(!running||!paused||resting)return;releaseInputs();mainMenu.hidden=true;panel.hidden=false;panel.scrollTop=0;close.focus({preventScroll:true});}
 function hide(focus=true){const was=open();panel.hidden=true;mainMenu.hidden=false;if(was&&focus)entry.focus({preventScroll:true});}
 close.onclick=()=>hide();
 panel.addEventListener('keydown',e=>{if(e.key==='Tab'){e.preventDefault();close.focus({preventScroll:true});}});
 return {show,hide,open,inspect:()=>({open:open(),menuMainHidden:mainMenu.hidden,image:{ready:photo.complete&&photo.naturalWidth>0,width:photo.naturalWidth,height:photo.naturalHeight},title:document.getElementById('hero-title').textContent,text:panel.innerText,rect:panel.getBoundingClientRect().toJSON(),scrollHeight:panel.scrollHeight,clientHeight:panel.clientHeight,paused,mode:perspective.inspect().mode})};
})();