// EXPERIENCE I: DOM-only menu, reversible pause and destructive action confirmation.
let uxPanel='closed',uxAdvanced=false,uxMaster=null,uxOutput=null,uxBoost=null,uxLimiter=null;
const AUDIO_BOOST=2.8;
// Preserve user gain semantics; independent fixed make-up gain and bounded final output.
function audioOutputChain(ac,input,boost=AUDIO_BOOST){const pre=ac.createGain(),lim=ac.createDynamicsCompressor(),out=ac.createWaveShaper();pre.gain.value=boost;lim.threshold.value=-10;lim.knee.value=8;lim.ratio.value=8;lim.attack.value=.003;lim.release.value=.13;const curve=new Float32Array(4097);for(let i=0;i<curve.length;i++){const x=i/2048-1,a=Math.abs(x);curve[i]=Math.sign(x)*(a<=.80?a:.80+.12*Math.tanh((a-.80)/.12));}out.curve=curve;input.connect(pre);pre.connect(lim);const trim=ac.createGain();trim.gain.value=.66;lim.connect(trim);trim.connect(out);out.connect(ac.destination);return {pre,lim,out};}
const uxStoreKey='zhiguai-experience-settings-v1';
let uxPrefs={volume:100,muted:false,joystick:null,voice:true,chapterPrompts:false};
try{const p=JSON.parse(localStorage.getItem(uxStoreKey)||'{}');if(Number.isFinite(p.volume))uxPrefs.volume=Math.max(0,Math.min(100,p.volume));uxPrefs.muted=p.muted===true;uxPrefs.voice=p.voice!==false;uxPrefs.chapterPrompts=p.chapterPrompts===true;if(['fixed','floating'].includes(p.joystick))uxPrefs.joystick=p.joystick;}catch(_){}
const uxEl=id=>document.getElementById(id);
function uxSave(){try{localStorage.setItem(uxStoreKey,JSON.stringify(uxPrefs));}catch(_){}}
function uxGain(){return uxPrefs.muted?0:uxPrefs.volume/100;}
function uxAudioBus(ac){if(!uxMaster||uxMaster.context!==ac){uxMaster=ac.createGain();uxMaster.gain.value=uxGain();const c=audioOutputChain(ac,uxMaster);uxBoost=c.pre;uxLimiter=c.lim;uxOutput=c.out;}return uxMaster;}
function uxVoiceRefresh(){const v=uxEl('voiceMode');v.textContent=uxPrefs.voice?'语音 · 开':'仅字幕';v.setAttribute('aria-pressed',String(uxPrefs.voice));}
function uxChapterRefresh(){const v=uxEl('chapterPrompts');v.textContent=uxPrefs.chapterPrompts?'完整弹窗':'轻量 · 自动';v.setAttribute('aria-pressed',String(uxPrefs.chapterPrompts));}
function uxSoundSync(){soundStatusRefresh();uxVoiceRefresh();uxEl('masterVolume').value=String(uxPrefs.volume);uxEl('volumeValue').textContent=uxPrefs.volume+'%';if(uxMaster&&uxMaster.context.state!=='closed'){const t=uxMaster.context.currentTime;uxMaster.gain.cancelScheduledValues(t);uxMaster.gain.setTargetAtTime(uxGain(),t,.015);}if(uxGain()===0)soundPreviewStop();}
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
 soundPreviewStop();uxShow('closed');mode='playing';releaseMovement();uxEl('menuOpen').focus({preventScroll:true});
}
function uxRequestRestart(){if(uxPanel!=='menu')return;soundPreviewStop();releaseMovement();uxShow('restart');uxEl('resetCancel').focus({preventScroll:true});}
function uxConfirmRestart(){
 if(uxPanel!=='restart')return;
 uxShow('closed');releaseMovement();
 // Reuse the original, tested replay path only after explicit consent.
 overlay('从头出发？','重新踏上荒山旅程。','重新开始','restart');uxEl('modalGo').click();
}
function uxInspect(){return {panel:uxPanel,advanced:uxAdvanced,volume:uxPrefs.volume,muted:uxPrefs.muted,voice:uxPrefs.voice,chapterPrompts:uxPrefs.chapterPrompts,gain:uxGain(),bus:uxMaster?.gain.value??null};}
function initExperience(){
 const ids={'lorePeek':'menuLore','pause':'menuPause','joyMode':'menuJoy','screenToggle':'menuRotate','full':'menuFull','reset':'menuReset','stats':'menuStats'};
 for(const [id,slot] of Object.entries(ids))uxEl(slot).append(uxEl(id));
 uxEl('reset').textContent='重新开始';uxEl('reset').onclick=uxRequestRestart;
 const pause=uxEl('pause').onclick;uxEl('pause').onclick=()=>{uxClose();pause();};
 const lore=uxEl('lorePeek').onclick;uxEl('lorePeek').onclick=()=>{uxClose();lore();};
 uxEl('menuOpen').onclick=uxOpen;uxEl('menuClose').onclick=uxClose;
 // Cloud-pass touch interactions may receive a trusted pointerup without a synthetic click.
 // Same hit-test pattern as the established fifth-chapter interact button; uxOpen's mode
 // guard prevents a following click from opening a second time. Keyboard/mouse stay unchanged.
 const menuButton=uxEl('menuOpen');
 menuButton.addEventListener('pointerup',e=>{
  if(chapter===5&&e.isTrusted&&e.pointerType==='touch'&&menuButton.contains(document.elementFromPoint(e.clientX,e.clientY)))uxOpen();
 });uxEl('resetCancel').onclick=uxClose;uxEl('resetConfirm').onclick=uxConfirmRestart;
 uxEl('advancedToggle').onclick=()=>uxSetAdvanced(!uxAdvanced);
 uxEl('chapterPrompts').onclick=()=>{uxPrefs.chapterPrompts=!uxPrefs.chapterPrompts;uxChapterRefresh();uxSave();};uxChapterRefresh();
 uxEl('soundMode').onclick=()=>{uxPrefs.muted=!uxPrefs.muted;uxSoundSync();uxSave();};
 uxEl('voiceMode').onclick=()=>{uxPrefs.voice=!uxPrefs.voice;if(!uxPrefs.voice)speechCancel();uxVoiceRefresh();uxSave();};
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
