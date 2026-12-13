// Independent presentation consumer of the parade pulse. Original formulas run first.
let ghostWind=0,ghostWeatherBefore=null,ghostWeatherAfter=null,ghostWeatherProbe=false;
function ghostWeatherSnapshot(){return {lamps:lamps.map(l=>({p:l.position.asArray(),intensity:l.intensity})),paper:paperMotion.map(a=>a.q.position.asArray()),flames:scene.meshes.filter(q=>['haunt flame','altar candle flame','kerosene small flame'].includes(q.name)).map(q=>({p:q.position.asArray(),y:q.scaling.y}))};}
function ghostWeather(){
 ghostWind=ghostParade.pulse();if(ghostWeatherProbe)ghostWeatherBefore=ghostWeatherSnapshot();if(ghostWind<=0){if(ghostWeatherProbe)ghostWeatherAfter=ghostWeatherBefore;return;}
 const low=matchMedia('(prefers-reduced-motion: reduce)').matches?.28:1;
 for(const l of lamps){const d=Math.hypot(l.position.x-x,l.position.z-z);if(d<18)l.intensity*=1-.25*ghostWind*low*(1-d/18);}
 for(const a of paperMotion){const d=Math.hypot(a.q.position.x-x,a.q.position.z-z);if(d<14){const w=ghostWind*low*(1-d/14);a.q.position.x+=.55*w*Math.sin(elapsed*3+a.phase);a.q.position.y+=.32*w;a.q.rotation.z+=.4*w;}}
 for(const q of scene.meshes){if(q.name!=='haunt flame'&&q.name!=='altar candle flame'&&q.name!=='kerosene small flame')continue;const d=Math.hypot(q.position.x-x,q.position.z-z);if(d<16)q.scaling.y*=1-.23*ghostWind*low*(1-d/16);}
 if(ghostWeatherProbe)ghostWeatherAfter=ghostWeatherSnapshot();
}
function ghostWeatherInfo(){ghostWeatherProbe=true;return {pulse:ghostWind,before:ghostWeatherBefore,after:ghostWeatherAfter};}
