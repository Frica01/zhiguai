// Environment follows actual moving shades, not the observer. The original
// lamp, paper and flame animation formulas run first on every game tick.
let ghostWind=0,ghostWeatherBefore=null,ghostWeatherAfter=null,ghostWeatherProbe=false;
const ghostWeatherNodes=Array.from({length:10},(_,i)=>scene.getTransformNodeByName('shade '+i));
const ghostWeatherMaterial=scene.getMaterialByName('parade ash silk');
const ghostWeatherFlames=scene.meshes.filter(q=>['haunt flame','altar candle flame','kerosene small flame'].includes(q.name));
if(!ghostWeatherMaterial||ghostWeatherNodes.some(q=>!q))throw Error('missing parade environment anchors');
function ghostWeatherSnapshot(){return {lamps:lamps.map(l=>({p:l.position.asArray(),intensity:l.intensity})),paper:paperMotion.map(a=>a.q.position.asArray()),flames:ghostWeatherFlames.map(q=>({p:q.position.asArray(),y:q.scaling.y}))};}
function ghostWeather(){
 const enabled=ghostWeatherNodes.filter(q=>q.isEnabled());
 ghostWind=enabled.length?clamp(ghostWeatherMaterial.alpha/.64,0,1):0;
 if(ghostWeatherProbe)ghostWeatherBefore=ghostWeatherSnapshot();
 if(ghostWind<=0){if(ghostWeatherProbe)ghostWeatherAfter=ghostWeatherBefore;return;}
 const low=matchMedia('(prefers-reduced-motion: reduce)').matches?.28:1;
 function field(p,r){let d=Infinity;for(const q of enabled)d=Math.min(d,Math.hypot(p.x-q.position.x,p.z-q.position.z));return ghostWind*low*Math.max(0,1-d/r);}
 for(const l of lamps)l.intensity*=1-.25*field(l.position,18);
 for(const a of paperMotion){const w=field(a.q.position,14);a.q.position.x+=.55*w*Math.sin(elapsed*3+a.phase);a.q.position.y+=.32*w;a.q.rotation.z+=.4*w;}
 for(const q of ghostWeatherFlames)q.scaling.y*=1-.23*field(q.position,18);
 if(ghostWeatherProbe)ghostWeatherAfter=ghostWeatherSnapshot();
}
function ghostWeatherInfo(){ghostWeatherProbe=true;return {pulse:ghostWind,before:ghostWeatherBefore,after:ghostWeatherAfter};}
