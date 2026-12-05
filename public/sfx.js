// Original, synthesized cartoon sound effects. Since rc.7 a few optional recorded
// samples (public/audio, generated for this game) can be layered on top.
// Each voice is [waveform, start Hz, end Hz, seconds, gain, delay].
export const SFX_PRESETS=Object.freeze({
 throw:[['noise',1600,450,.13,.10,0],['sine',350,120,.10,.045,0]],
 giftthrow:[['triangle',410,170,.15,.09,0],['noise',1200,400,.12,.06,0]],
 snowstorm:[['noise',2200,800,.075,.10,0],['square',155,95,.065,.028,0]],
 giftlauncher:[['triangle',120,46,.30,.15,0],['noise',950,180,.23,.09,0],['sine',820,170,.24,.065,.035]],
 triple:[['noise',1900,450,.12,.10,0],['noise',2300,600,.12,.08,.04],['triangle',200,70,.16,.085,0]],
 snowhit:[['noise',780,180,.13,.09,0],['sine',150,70,.08,.055,0]],
 giftpop:[['triangle',190,68,.22,.11,0],['noise',1800,300,.18,.10,0]],
 punch:[['noise',1350,390,.15,.095,0],['triangle',290,125,.09,.04,0]],
 bonk:[['sine',180,55,.16,.14,0],['triangle',720,390,.19,.085,.025],['sine',440,600,.13,.045,.13]],
 horn:[['sawtooth',310,330,.18,.07,0],['triangle',410,390,.19,.10,.20],['square',510,275,.20,.035,.40]],
 confetti:[['noise',3000,600,.18,.07,0],['sine',740,1040,.19,.065,.02],['sine',980,1310,.18,.05,.10]],
 spring:[['triangle',140,870,.28,.12,0],['sine',870,420,.15,.075,.21]],
 surpriseConfetti:[['noise',3000,600,.18,.07,0],['sine',740,1040,.19,.065,.02],['sine',980,1310,.18,.05,.10]],
 springpad:[['triangle',120,850,.24,.12,0],['sine',820,450,.14,.075,.18]],
 // rc.9: the roaming Krampus grabs an elf: low growl, thump and a jingle of his chains.
 krampusCatch:[['sawtooth',96,52,.34,.09,0],['noise',380,120,.22,.1,0],['triangle',150,70,.2,.12,.03],['square',1480,1320,.12,.025,.12],['square',1760,1600,.1,.02,.2]],
 krampus:[['sawtooth',83,39,.48,.12,0],['triangle',119,57,.49,.15,0],['noise',420,105,.49,.13,0],['square',620,160,.24,.055,.05],['triangle',197,71,.42,.09,.38],['noise',1300,270,.22,.07,.45]],
 bonus:[['sine',523,620,.13,.075,0],['sine',659,780,.14,.075,.11],['sine',880,1047,.23,.075,.22]],
 treat:[['triangle',392,523,.12,.07,0],['sine',784,1047,.16,.06,.09],['sine',1175,1568,.2,.045,.18]],
 bell:[['sine',1568,1560,.5,.07,0],['sine',2352,2340,.42,.04,0],['triangle',3136,3120,.3,.025,.01],['sine',1976,1970,.45,.03,.12]],
 // rc.11 Nordwiese: sleigh bells (Santa), a turbo whoosh, a tree flying off and landing, the finish fanfare.
 jingle:[['square',2093,2080,.12,.03,0],['square',2637,2620,.12,.025,.06],['triangle',3136,3100,.18,.03,.12],['square',2349,2330,.12,.025,.2],['sine',1568,1560,.3,.04,0]],
 boost:[['sawtooth',220,880,.3,.06,0],['noise',800,3000,.25,.06,0],['sine',660,1320,.2,.05,.12]],
 toss:[['noise',900,250,.3,.09,0],['triangle',260,140,.25,.07,0]],
 thud:[['sine',120,45,.28,.15,0],['noise',500,120,.2,.1,0],['triangle',90,60,.2,.08,.02]],
 finish:[['sine',784,790,.14,.07,0],['sine',988,990,.14,.07,.12],['sine',1175,1180,.14,.07,.24],['sine',1568,1570,.3,.07,.36]],
 // rc.12: a short brass fanfare for each podium place, a firework bang with crackle, a snowball
 // set onto a snowman (soft crunch).
 fanfare:[['sawtooth',392,392,.13,.045,0],['sawtooth',523,523,.13,.045,.12],['sawtooth',659,659,.13,.045,.24],['sawtooth',784,784,.42,.05,.36],['square',1047,1047,.4,.022,.38],['triangle',523,523,.42,.05,.38]],
 firework:[['noise',3000,600,.12,.12,0],['sine',180,60,.3,.1,0],['noise',6000,4000,.45,.035,.1],['triangle',2600,2200,.08,.02,.2],['triangle',3100,2800,.08,.02,.32]],
 snowstack:[['noise',700,200,.16,.09,0],['sine',150,70,.2,.1,0],['noise',1600,900,.1,.04,.05]],
 // rc.13 Backstube & Werkstatt: a baking tray going into or out of the oven (metal clank), the
 // little shop bell for a fulfilled order or wish, two hammer taps at the repair bench.
 clank:[['square',520,380,.08,.05,0],['noise',2600,900,.1,.06,0],['triangle',1240,1180,.2,.03,.02]],
 order:[['sine',1760,1755,.32,.07,0],['sine',2637,2630,.22,.03,0],['sine',2093,2090,.32,.06,.16],['sine',3136,3130,.2,.025,.16]],
 repair:[['noise',1800,600,.05,.08,0],['square',300,200,.05,.04,0],['noise',1900,650,.05,.08,.15],['square',320,210,.05,.04,.15],['triangle',900,1250,.14,.03,.3]],
 // rc.14 Lichterbaum & Schneeballkönig: a wooden target knocked over (hollow clonk and a
 // little ding), a light stage of the tree (rising shimmer), the crown changing heads.
 targethit:[['triangle',420,210,.09,.1,0],['noise',1400,380,.08,.07,0],['sine',1319,1310,.22,.045,.06],['sine',1976,1970,.18,.025,.06]],
 treestage:[['sine',784,788,.2,.06,0],['sine',988,992,.2,.06,.1],['sine',1175,1180,.2,.06,.2],['sine',1568,1572,.36,.06,.3],['triangle',3136,3300,.3,.02,.32],['noise',6000,4200,.3,.02,.34]],
 crown:[['sawtooth',523,523,.12,.045,0],['sawtooth',784,784,.3,.05,.11],['triangle',1047,1047,.3,.04,.11],['sine',2093,2400,.25,.025,.2]],
 // rc.15 Eisbahn, Schatzkarte & Hürdenlauf: a comet caught on the ice (rising sparkle), an elf
 // bouncing off a snow bollard (soft boing), a treasure chest opening (creaking lid and coins),
 // a knocked-over hurdle (wooden clatter) and a clean jump over one (light whoosh).
 comet:[['sine',1319,1760,.18,.06,0],['sine',1760,2349,.22,.05,.08],['triangle',2637,3136,.25,.03,.16],['noise',7000,5000,.2,.02,.05]],
 bump:[['sine',220,140,.16,.1,0],['triangle',330,520,.12,.05,.03],['noise',900,300,.08,.05,0]],
 chest:[['sawtooth',180,240,.18,.035,0],['noise',1200,500,.12,.05,0],['sine',1568,1560,.3,.06,.16],['sine',2093,2090,.3,.05,.24],['sine',2637,2630,.35,.04,.32]],
 hurdle:[['noise',1600,400,.1,.09,0],['triangle',300,160,.12,.08,0],['noise',1300,350,.09,.07,.12],['triangle',260,140,.1,.06,.12]],
 hop:[['noise',2400,1200,.08,.04,0],['sine',660,990,.1,.04,0]],
 // rc.16 Quizshow & Schneeburg: a snow block collapsing (soft thump and trickling snow), a guess
 // fixed on the number line (two quick rising pings).
 crumble:[['noise',900,180,.22,.12,0],['sine',130,55,.2,.11,0],['noise',2600,900,.3,.05,.12],['noise',1700,500,.2,.04,.26]],
 lockin:[['sine',988,992,.09,.05,0],['sine',1319,1325,.16,.05,.08],['triangle',2637,2640,.12,.015,.08]],
 // rc.17 Rodelhang: a wooden sled set down in the snow (knock, soft swish).
 sled:[['triangle',240,150,.08,.08,0],['noise',1500,500,.2,.07,.03],['sine',520,380,.06,.03,0]],
 // rc.18 Party-Gaudi: a group dance (rising festive chord with a shaker), slipping on ice
 // (a swish and a soft bump), the plaza cannon (a deep boom, a puff of snow).
 groupdance:[['triangle',523,527,.18,.06,0],['triangle',659,663,.18,.05,.06],['triangle',784,790,.22,.05,.12],['triangle',1047,1050,.3,.05,.18],['noise',5200,3800,.25,.03,0]],
 slip:[['noise',2600,900,.16,.07,0],['sine',380,180,.12,.05,.08],['triangle',160,70,.12,.08,.2]],
 cannon:[['sine',95,38,.45,.17,0],['noise',700,120,.4,.14,0],['noise',2400,600,.25,.06,.05]],
 // rc.18 Schneeballschlacht 2.0: picking up a power-up (sparkling arpeggio), a giant throw (heavy
 // whoosh), a hit caught by the Schutzmütze (soft woolly thud and a ping), the castle taken (fanfare).
 powerup:[['sine',880,885,.1,.05,0],['sine',1175,1180,.1,.05,.06],['sine',1568,1575,.16,.05,.12],['noise',6000,4000,.18,.02,0]],
 giantthrow:[['noise',900,200,.3,.13,0],['triangle',140,55,.28,.1,0]],
 shield:[['noise',600,250,.12,.08,0],['sine',1320,1300,.18,.05,.06]],
 castle:[['square',392,394,.14,.04,0],['square',523,526,.14,.04,.13],['square',659,662,.3,.045,.26],['triangle',196,198,.4,.05,0]],
 // rc.18 Bonus-Ereignisse: the Goldene Minute (a bright rising chime with a shimmer), the storm
 // (a howling gust), a gift from Santa picked up (a sleigh-bell pop).
 golden:[['sine',784,788,.2,.06,0],['sine',988,992,.2,.06,.1],['sine',1319,1324,.3,.06,.2],['sine',1760,1768,.4,.04,.3],['noise',7000,5200,.4,.025,.1]],
 storm:[['noise',500,1400,.5,.11,0],['noise',1400,450,.5,.09,.42],['sine',210,150,.5,.03,.1]],
 present:[['triangle',1047,1052,.12,.06,0],['triangle',1319,1325,.16,.05,.07],['noise',8000,6000,.1,.03,0],['sine',2093,2100,.2,.03,.12]],
});
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export function spatialMix(x,z,listener,yaw=0){
 if(!Number.isFinite(x)||!Number.isFinite(z)||!listener||!Number.isFinite(listener.x)||!Number.isFinite(listener.z))return {gain:0,pan:0};
 const dx=x-listener.x,dz=z-listener.z,d=Math.hypot(dx,dz);
 return {gain:d>=36?0:Math.pow(1-d/36,2)/(1+.09*d),pan:d<.1?0:clamp((-dx*Math.cos(yaw)+dz*Math.sin(yaw))/d,-1,1)};
}
export class ChaosSfx{
 constructor(ctx){this.ctx=ctx;this.active=0;this.bus=ctx.createGain();this.bus.gain.value=.78;this.compressor=ctx.createDynamicsCompressor();this.bus.connect(this.compressor);this.compressor.connect(ctx.destination);
  this.noise=ctx.createBuffer(1,Math.ceil(ctx.sampleRate*.5),ctx.sampleRate);const data=this.noise.getChannelData(0);for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1;
 }
 // Optional recorded samples (rc.7): decoded once, played through the same bus.
 // Repeated calls (every sound toggle) reuse the first download.
 loadSample(kind,url){this.loads||=new Map();const key=kind+'|'+url;if(!this.loads.has(key))this.loads.set(key,(async()=>{try{const r=await fetch(url);if(!r.ok)return false;const data=await r.arrayBuffer();this.samples||=new Map();this.samples.set(kind,await this.ctx.decodeAudioData(data));return true;}catch{this.loads.delete(key);return false;}})());return this.loads.get(key);}
 playSample(kind,mix){const buffer=this.samples?.get(kind),c=this.ctx;if(!buffer||c.state!=='running'||!mix||!Number.isFinite(mix.gain)||mix.gain<.012)return false;
  const src=c.createBufferSource(),out=c.createGain();src.buffer=buffer;out.gain.value=clamp(mix.gain,0,1);src.connect(out);
  const pan=typeof c.createStereoPanner==='function'?c.createStereoPanner():null;if(pan){pan.pan.value=clamp(mix.pan||0,-1,1);out.connect(pan);pan.connect(this.bus);}else out.connect(this.bus);
  src.onended=()=>{src.disconnect();out.disconnect();pan?.disconnect();};src.start();return true;}
 play(kind,mix){const c=this.ctx,preset=Object.hasOwn(SFX_PRESETS,kind)?SFX_PRESETS[kind]:null;if(!preset||c.state!=='running'||!mix||!Number.isFinite(mix.gain)||mix.gain<.012||(this.active>=24&&kind!=='krampus'))return false;
  const out=c.createGain();out.gain.value=clamp(mix.gain,0,1);const pan=typeof c.createStereoPanner==='function'?c.createStereoPanner():null;
  if(pan){pan.pan.value=clamp(mix.pan||0,-1,1);out.connect(pan);pan.connect(this.bus);}else out.connect(this.bus);
  this.active++;let pending=preset.length;const start=c.currentTime;
  for(const [type,from,to,duration,volume,delay] of preset){const t=start+delay,end=t+duration;const g=c.createGain();g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(volume,t+Math.min(.012,duration/3));g.gain.exponentialRampToValueAtTime(.0001,end);g.connect(out);let source,filter;
   if(type==='noise'){source=c.createBufferSource();source.buffer=this.noise;filter=c.createBiquadFilter();filter.type='lowpass';filter.frequency.setValueAtTime(from,t);filter.frequency.exponentialRampToValueAtTime(to,end);source.connect(filter);filter.connect(g);}else{source=c.createOscillator();source.type=type;source.frequency.setValueAtTime(from,t);source.frequency.exponentialRampToValueAtTime(to,end);source.connect(g);}
   source.onended=()=>{source.disconnect();filter?.disconnect();g.disconnect();if(--pending===0){out.disconnect();pan?.disconnect();this.active--;}};source.start(t);source.stop(end+.008);
  }return true;
 }
}
