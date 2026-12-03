// Background music (rc.7): original instrumental tracks generated for this game
// (see public/audio/README.md). Streams via <audio>, routed through the shared
// AudioContext so the game's sound switch, volume slider and ducking all apply.
export const MUSIC_TRACKS=Object.freeze({
 contest:['/assets/audio/contest-1.mp3','/assets/audio/contest-2.mp3'],
 village:['/assets/audio/village-1.mp3','/assets/audio/village-2.mp3'],
});
// The tracks are mastered loud (about -14 LUFS); keep them under effects and voice.
export const MUSIC_HEADROOM=.42;
export function moodFor(state){
 if(!state||state.paused)return 'off';
 if(state.phase==='contest')return 'contest';
 if(state.phase==='lobby'||state.phase==='free')return 'village';
 return 'off';
}
export class GameMusic{
 constructor(ctx,volume=.5,tracks=MUSIC_TRACKS){
  this.ctx=ctx;this.tracks=tracks;this.volume=volume;this.enabled=true;this.mood='off';this.index=0;this.current=null;
  this.out=ctx.createGain();this.duckGain=ctx.createGain();this.out.connect(this.duckGain);this.duckGain.connect(ctx.destination);this.applyVolume();
 }
 applyVolume(){this.out.gain.setTargetAtTime(this.enabled?this.volume*MUSIC_HEADROOM:0,this.ctx.currentTime,.08);}
 setVolume(v){this.volume=Math.max(0,Math.min(1,Number(v)||0));this.applyVolume();}
 setEnabled(on){this.enabled=!!on;this.applyVolume();if(!on)this.stop(.2);else if(this.mood!=='off'&&!this.current)this.start(this.mood);}
 // Krampus, results fanfare etc.: briefly lower the music, then recover.
 duck(seconds=2.5,level=.18){const g=this.duckGain.gain,t=this.ctx.currentTime;g.cancelScheduledValues(t);g.setTargetAtTime(level,t,.05);g.setTargetAtTime(1,t+seconds,.6);}
 setMood(mood,round=0){
  if(mood===this.mood)return;this.mood=mood;
  if(mood==='off'||!this.tracks[mood]?.length){this.stop(1.6);return;}
  this.index=Math.abs(round|0)%this.tracks[mood].length;this.start(mood);
 }
 start(mood){
  if(!this.enabled||this.volume<=0)return;const list=this.tracks[mood];if(!list?.length)return;
  const el=new Audio(list[this.index%list.length]);el.preload='auto';el.crossOrigin='anonymous';
  let src;try{src=this.ctx.createMediaElementSource(el);}catch{return;}
  const gain=this.ctx.createGain(),t=this.ctx.currentTime;gain.gain.setValueAtTime(.0001,t);gain.gain.exponentialRampToValueAtTime(1,t+1.8);src.connect(gain);gain.connect(this.out);
  const track={el,src,gain,mood,fading:false};
  // Crossfade into the next take shortly before the end, so the music never stops mid-round.
  el.addEventListener('timeupdate',()=>{if(!track.fading&&this.current===track&&el.duration&&el.currentTime>el.duration-2.6){this.index++;this.stop(2.4);this.start(mood);}});
  el.addEventListener('error',()=>{if(this.current===track)this.current=null;});
  this.stop(1.6);this.current=track;el.play().catch(()=>{if(this.current===track)this.current=null;});
 }
 stop(seconds=1.6){
  const track=this.current;if(!track)return;this.current=null;track.fading=true;const t=this.ctx.currentTime;
  track.gain.gain.cancelScheduledValues(t);track.gain.gain.setValueAtTime(Math.max(.0001,track.gain.gain.value),t);track.gain.gain.exponentialRampToValueAtTime(.0001,t+seconds);
  setTimeout(()=>{track.el.pause();track.el.removeAttribute('src');track.el.load();track.src.disconnect();track.gain.disconnect();},seconds*1000+120);
 }
}
