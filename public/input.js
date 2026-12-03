// Robust keyboard and mouse input (rc.8).
//
// Some remote-control and macro tools (TeamViewer, for example) deliver letter keys
// as instant taps: keydown and keyup within the same millisecond, followed by a new
// tap every 15–35 ms while the key is held. A human key release is never that fast.
// HeldKeys therefore keeps a key "held" after such a synthetic tap until the taps
// stop, so walking stays smooth. Real releases apply immediately.
export const TAP_MS=12;
export const FIRST_TAP_HOLD=620;   // covers the ~0.5 s gap before key repeat starts
export const REPEAT_TAP_HOLD=140;  // covers the 15–35 ms gaps between repeated taps
export const MOVE_KEYS=Object.freeze(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyF']);

export class HeldKeys{
 constructor(onRelease=()=>{},schedule=(fn,ms)=>setTimeout(fn,ms),cancel=handle=>clearTimeout(handle)){
  this.keys=new Set();this.down=new Map();this.timers=new Map();this.taps=new Map();
  this.onRelease=onRelease;this.schedule=schedule;this.cancel=cancel;
 }
 // True for a fresh press (start one-shot actions), false while the key is still held.
 press(code,t){const held=this.keys.has(code);this.stopTimer(code);this.down.set(code,t);this.keys.add(code);return !held;}
 // True when the key is released now; false while a synthetic tap is bridged.
 release(code,t,bridgeTaps=true){
  const since=t-(this.down.get(code)??-Infinity);
  if(bridgeTaps&&since<TAP_MS&&this.keys.has(code)){
   const n=(this.taps.get(code)||0)+1;this.taps.set(code,n);this.stopTimer(code);
   this.timers.set(code,this.schedule(()=>{this.timers.delete(code);this.taps.delete(code);if(this.keys.delete(code))this.onRelease(code);},n>1?REPEAT_TAP_HOLD:FIRST_TAP_HOLD));
   return false;
  }
  this.stopTimer(code);this.taps.delete(code);return this.keys.delete(code);
 }
 stopTimer(code){const handle=this.timers.get(code);if(handle!==undefined){this.cancel(handle);this.timers.delete(code);}}
 has(code){return this.keys.has(code);}
 get size(){return this.keys.size;}
 clear(){for(const handle of this.timers.values())this.cancel(handle);this.timers.clear();this.taps.clear();this.keys.clear();}
}

// Chrome on Windows occasionally reports one huge movementX/Y value while the
// pointer is locked, and remote-desktop tools can cause jumps. An isolated spike
// right after slow movement is dropped; a genuine fast flick loses only its first
// event, because the next large delta passes.
export const SPIKE_PX=160;
export const CALM_PX=45;
export function filterMouse(previous,dx,dy){
 const magnitude=Math.hypot(dx,dy);
 if(!Number.isFinite(magnitude))return {dx:0,dy:0,previous};
 if(magnitude>SPIKE_PX&&previous<CALM_PX)return {dx:0,dy:0,previous:magnitude};
 return {dx,dy,previous:magnitude};
}

// Left-button handling without pointer lock: a click captures the mouse, a drag
// turns the camera directly (works over remote desktop and when capture fails).
export const DRAG_START_PX=5;
export class ClickOrDrag{
 constructor(){this.active=false;this.dragging=false;this.distance=0;}
 down(){this.active=true;this.dragging=false;this.distance=0;}
 move(dx,dy){if(!this.active)return false;this.distance+=Math.hypot(dx,dy);if(this.distance>=DRAG_START_PX)this.dragging=true;return this.dragging;}
 // Returns 'click' (capture the mouse), 'drag' (camera turned) or '' (nothing pending).
 up(){if(!this.active)return '';const result=this.dragging?'drag':'click';this.active=this.dragging=false;this.distance=0;return result;}
 cancel(){this.active=this.dragging=false;this.distance=0;}
}
