// Continuous-input prediction mirrors server.py's axis collision and speed rules.
// The server remains authoritative; this module never sends positions or scores.
import {OBSTACLES,BOUNDS,WORLD} from './world-layout.js';
import {TRACK,onTrack} from './nordwiese.js';
import {sledVelocity} from './rodel.js';
export {OBSTACLES};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const angleDelta=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
// Low obstacles (rc.8), same rule as server.py: benches and fences can be jumped over and
// stood on once the feet reach their top; fences need a high jump (extra clearance).
// rc.12: the steps of the award podium work like benches.
// rc.18: the benches facing the fireplace in the Wichtelstube ('benchSouth') too.
export const JUMPABLE=Object.freeze({bench:0,benchSouth:0,fence:.1,podium:0});
export const OBSTACLE_TOPS=Object.freeze(OBSTACLES.map(([ox,oz,hx,hz])=>{const q=WORLD.props.find(q=>q[6] in JUMPABLE&&Math.abs(q[0]-ox)<1e-6&&Math.abs(q[1]-oz)<1e-6&&Math.abs(q[2]/2-hx)<1e-6&&Math.abs(q[3]/2-hz)<1e-6);return q?q[4]+JUMPABLE[q[6]]:Infinity;}));
const LOWEST_TOP=Math.min(...OBSTACLE_TOPS);
export function solid(y=0){return y<LOWEST_TOP?OBSTACLES:OBSTACLES.filter((o,i)=>y<OBSTACLE_TOPS[i]);}
export function groundHeight(x,z,y,margin=.45){
 if(!(y>=LOWEST_TOP))return 0;let best=0;
 OBSTACLES.forEach(([ox,oz,hx,hz],i)=>{const top=OBSTACLE_TOPS[i];if(top<=y+1e-6&&top>best&&Math.abs(x-ox)<hx+margin&&Math.abs(z-oz)<hz+margin)best=top;});
 return best;
}
export function blocked(x,z,margin=.45,y=0){return solid(y).some(([ox,oz,hx,hz])=>Math.abs(x-ox)<hx+margin&&Math.abs(z-oz)<hz+margin);}
export function clearLine(x,z,tx,tz,margin=.03,obstacles=OBSTACLES){
 const minx=Math.min(x,tx),maxx=Math.max(x,tx),minz=Math.min(z,tz),maxz=Math.max(z,tz);
 for(const [ox,oz,hx,hz] of obstacles){if(maxx<ox-hx-margin||minx>ox+hx+margin||maxz<oz-hz-margin||minz>oz+hz+margin)continue;let lo=0,hi=1;
  for(const [a,d,mn,mx] of [[x,tx-x,ox-hx-margin,ox+hx+margin],[z,tz-z,oz-hz-margin,oz+hz+margin]]){
   if(Math.abs(d)<1e-10){if(a<=mn||a>=mx){lo=2;break;}}
   else{let u=(mn-a)/d,v=(mx-a)/d;lo=Math.max(lo,Math.min(u,v));hi=Math.min(hi,Math.max(u,v));if(lo>hi)break;}
  }if(lo<=hi)return false;
 }return true;
}
export function move(x,z,dx,dz,y=0){
 const walls=solid(y);
 const nx=clamp(x+dx,BOUNDS[0],BOUNDS[1]);if(!blocked(nx,z,.45,y)&&clearLine(x,z,nx,z,.45,walls))x=nx;
 const nz=clamp(z+dz,BOUNDS[2],BOUNDS[3]);if(!blocked(x,nz,.45,y)&&clearLine(x,z,x,nz,.45,walls))z=nz;
 return [x,z];
}
export function inputVector(keys,yaw,lastAim,aim=false){
 const f=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'));
 const r=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'));
 let x=Math.sin(yaw)*f-Math.cos(yaw)*r,z=Math.cos(yaw)*f+Math.sin(yaw)*r;
 const mag=Math.max(1,Math.hypot(x,z));x/=mag;z/=mag;
 return {x,z,a:aim?yaw:Math.abs(x)+Math.abs(z)>.1?Math.atan2(x,z):lastAim,run:keys.has('ShiftLeft')||keys.has('ShiftRight')};
}
// sleigh (rc.11 race): {go, boost}. Same rule as server.py: the velocity follows the input with
// the track's grip, deep snow beside the track slows down, nothing moves before the start.
export function sleighVelocity(p,input,dt,speedScale,sleigh){
 const top=(input.run?TRACK.sprint:TRACK.speed)*speedScale*(onTrack(p.x,p.z)?1:TRACK.offtrack)*(sleigh.boost?TRACK.boost:1),a=1-Math.exp(-dt*TRACK.grip);
 p.slideX=(p.slideX||0)+(input.x*top-(p.slideX||0))*a;p.slideZ=(p.slideZ||0)+(input.z*top-(p.slideZ||0))*a;
 if(!sleigh.go)p.slideX=p.slideZ=0;return [p.slideX,p.slideZ];
}
export function predict(p,input,dt,now,rtt,speedScale=1,ice=false,sleigh=null){
 dt=clamp(dt,0,.1);const speed=(input.run?9:6)*speedScale;
 let vx=input.x*speed,vz=input.z*speed;
 // rc.17: {free:true} is a free sled in lobby and preparation (rodel.js), otherwise the race.
 if(sleigh)[vx,vz]=sleigh.free?sledVelocity(p,input,dt,speedScale):sleighVelocity(p,input,dt,speedScale,sleigh);
 // rc.18: a number is the grip of an ice patch on the paths (gaudi.js), true the ice rink's 2.7.
 else if(ice){const a=1-Math.exp(-dt*(typeof ice==='number'?ice:2.7));p.slideX=(p.slideX||0)+(vx-(p.slideX||0))*a;p.slideZ=(p.slideZ||0)+(vz-(p.slideZ||0))*a;vx=p.slideX;vz=p.slideZ;}else{p.slideX=vx;p.slideZ=vz;}
 // Advance the local avatar immediately, then gently correct toward a bounded
 // estimate of server position. This is continuous-input prediction, not exact replay.
 // Feet height for low obstacles: the higher of the smoothed and the latest server height.
 const feet=Math.max(p.y||0,p.ty||0);
 const [nx,nz]=move(p.x,p.z,vx*dt,vz*dt,feet);if(Math.abs(nx-p.x)<1e-8&&Math.abs(vx)>.1)p.slideX=0;if(Math.abs(nz-p.z)<1e-8&&Math.abs(vz)>.1)p.slideZ=0;p.x=nx;p.z=nz;
 const age=clamp((now-p.received+(rtt||0)*.5)/1000,0,.18);
 const [tx,tz]=move(p.tx,p.tz,vx*age,vz*age,p.ty||0);
 const err=Math.hypot(tx-p.x,tz-p.z),ease=1-Math.exp(-dt*8);
 if(err>3.5){p.x=p.tx;p.z=p.tz;p.slideX=p.slideZ=0;}else [p.x,p.z]=move(p.x,p.z,(tx-p.x)*ease,(tz-p.z)*ease,feet);
 p.y+=(p.ty-p.y)*(1-Math.exp(-dt*18));p.a+=angleDelta(p.a,input.a)*(1-Math.exp(-dt*18));p.moving=Math.hypot(vx,vz)>.25;
}
export function sample(history,t){
 if(!history.length)return null;
 while(history.length>2&&history[1].t<=t)history.shift();
 const a=history[0],b=history[1];if(!b||t<=a.t)return a;
 const f=clamp((t-a.t)/Math.max(1,b.t-a.t),0,1);
 return {x:a.x+(b.x-a.x)*f,z:a.z+(b.z-a.z)*f,y:a.y+(b.y-a.y)*f,a:(a.a||0)+angleDelta(a.a||0,b.a||0)*f};
}
export function appendSample(history,s){
 if(history.length&&s.t<=history.at(-1).t)history.pop();
 // Teleports, e.g. new round reset, must never interpolate across the village.
 if(history.length&&Math.hypot(s.x-history.at(-1).x,s.z-history.at(-1).z)>5)history.length=0;
 history.push(s);if(history.length>8)history.shift();
}
