// EXPERIENCE I: DOM-only menu, reversible pause and destructive action confirmation.
let uxPanel='closed',uxAdvanced=false,uxMaster=null;
const uxStoreKey='zhiguai-experience-settings-v1';
let uxPrefs={volume:100,muted:false,joystick:null};
try{const p=JSON.parse(localStorage.getItem(uxStoreKey)||'{}');if(Number.isFinite(p.volume))uxPrefs.volume=Math.max(0,Math.min(100,p.volume));uxPrefs.muted=p.muted===true;if(['fixed','floating'].includes(p.joystick))uxPrefs.joystick=p.joystick;}catch(_){}
const uxEl=id=>document.getElementById(id);
function uxSave(){try{localStorage.setItem(uxStoreKey,JSON.stringify(uxPrefs));}catch(_){}}
function uxGain(){return uxPrefs.muted?0:uxPrefs.volume/100;}
function uxAudioBus(ac){if(!uxMaster||uxMaster.context!==ac){uxMaster=ac.createGain();uxMaster.gain.value=uxGain();uxMaster.connect(ac.destination);}return uxMaster;}
function uxSoundSync(){uxEl('soundMode').textContent=uxPrefs.muted?'开启声音':'静音';uxEl('soundMode').setAttribute('aria-pressed',String(!uxPrefs.muted));uxEl('masterVolume').value=String(uxPrefs.volume);uxEl('volumeValue').textContent=uxPrefs.volume+'%';if(uxMaster)uxMaster.gain.setTargetAtTime(uxGain(),uxMaster.context.currentTime,.015);}
function uxSetAdvanced(v){uxAdvanced=v;uxEl('advancedSettings').hidden=!v;uxEl('advancedToggle').setAttribute('aria-expanded',String(v));uxEl('advancedToggle').textContent=v?'高级设置 · 收起':'高级设置 · 展开';}
function uxShow(panel){
 uxPanel=panel;uxEl('settingsMenu').hidden=panel!=='menu';uxEl('restartDialog').hidden=panel!=='restart';uxEl('menuOpen').setAttribute('aria-expanded',String(panel!=='closed'));
}
function uxOpen(){
 if(mode!=='playing'||loreOpen()||npcOpen()||ward?.active||opening>0)return;
 releaseMovement();mode='menu';uxSetAdvanced(false);uxShow('menu');uxEl('settingsScroll').scrollTop=0;uxEl('menuClose').focus({preventScroll:true});
}
function uxClose(){
 if(uxPanel==='closed')return;
 uxShow('closed');mode='playing';releaseMovement();uxEl('menuOpen').focus({preventScroll:true});
}
function uxRequestRestart(){if(uxPanel!=='menu')return;releaseMovement();uxShow('restart');uxEl('resetCancel').focus({preventScroll:true});}
function uxConfirmRestart(){
 if(uxPanel!=='restart')return;
 uxShow('closed');releaseMovement();
 // Reuse the original, tested replay path only after explicit consent.
 overlay('从头出发？','重新踏上荒山旅程。','重新开始','restart');uxEl('modalGo').click();
}
function uxInspect(){return {panel:uxPanel,advanced:uxAdvanced,volume:uxPrefs.volume,muted:uxPrefs.muted,gain:uxGain(),bus:uxMaster?.gain.value??null};}
function initExperience(){
 const ids={'lorePeek':'menuLore','pause':'menuPause','joyMode':'menuJoy','screenToggle':'menuRotate','full':'menuFull','reset':'menuReset','stats':'menuStats'};
 for(const [id,slot] of Object.entries(ids))uxEl(slot).append(uxEl(id));
 uxEl('reset').textContent='重新开始';uxEl('reset').onclick=uxRequestRestart;
 const pause=uxEl('pause').onclick;uxEl('pause').onclick=()=>{uxClose();pause();};
 const lore=uxEl('lorePeek').onclick;uxEl('lorePeek').onclick=()=>{uxClose();lore();};
 uxEl('menuOpen').onclick=uxOpen;uxEl('menuClose').onclick=uxClose;uxEl('resetCancel').onclick=uxClose;uxEl('resetConfirm').onclick=uxConfirmRestart;
 uxEl('advancedToggle').onclick=()=>uxSetAdvanced(!uxAdvanced);
 uxEl('soundMode').onclick=()=>{uxPrefs.muted=!uxPrefs.muted;uxSoundSync();uxSave();};
 uxEl('masterVolume').oninput=e=>{uxPrefs.volume=Number(e.target.value);uxSoundSync();uxSave();};
 if(uxPrefs.joystick)floatModeSet(uxPrefs.joystick);
 uxEl('joyMode').onclick=()=>{floatModeSet(floatMode==='floating'?'fixed':'floating');uxPrefs.joystick=floatMode;uxSave();};
 uxSoundSync();
 // Logical vertical scrolling on manually rotated portrait screens.
 const scroll=uxEl('settingsScroll');let drag=null;
 scroll.addEventListener('touchstart',e=>{if(displayRotation!==90||e.touches.length!==1||e.target.closest('input')){drag=null;return;}const t=e.changedTouches[0];drag={id:t.identifier,y:stagePoint(t.clientX,t.clientY).y,top:scroll.scrollTop,swipe:false};},{passive:true});
 scroll.addEventListener('touchmove',e=>{if(!drag)return;const t=Array.from(e.changedTouches).find(q=>q.identifier===drag.id);if(!t)return;const dy=stagePoint(t.clientX,t.clientY).y-drag.y;if(Math.abs(dy)>8||drag.swipe){drag.swipe=true;scroll.scrollTop=drag.top-dy;if(e.cancelable)e.preventDefault();}},{passive:false});
 scroll.addEventListener('touchend',e=>{if(!drag)return;if(drag.swipe&&e.cancelable)e.preventDefault();drag=null;},{passive:false});
 scroll.addEventListener('touchcancel',()=>{drag=null;});
 window.addEventListener('keydown',e=>{if(e.key==='Escape'&&uxPanel!=='closed'){e.preventDefault();uxClose();}});
}
