// Continuous-input prediction mirrors server.py's axis collision and speed rules.
// The server remains authoritative; this module never sends positions or scores.
import {OBSTACLES,BOUNDS} from './world-layout.js';
export {OBSTACLES};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const angleDelta=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
export function blocked(x,z,margin=.45){return OBSTACLES.some(([ox,oz,hx,hz])=>Math.abs(x-ox)<hx+margin&&Math.abs(z-oz)<hz+margin);}
export function clearLine(x,z,tx,tz,margin=.03){
 const minx=Math.min(x,tx),maxx=Math.max(x,tx),minz=Math.min(z,tz),maxz=Math.max(z,tz);
 for(const [ox,oz,hx,hz] of OBSTACLES){if(maxx<ox-hx-margin||minx>ox+hx+margin||maxz<oz-hz-margin||minz>oz+hz+margin)continue;let lo=0,hi=1;
  for(const [a,d,mn,mx] of [[x,tx-x,ox-hx-margin,ox+hx+margin],[z,tz-z,oz-hz-margin,oz+hz+margin]]){
   if(Math.abs(d)<1e-10){if(a<=mn||a>=mx){lo=2;break;}}
   else{let u=(mn-a)/d,v=(mx-a)/d;lo=Math.max(lo,Math.min(u,v));hi=Math.min(hi,Math.max(u,v));if(lo>hi)break;}
  }if(lo<=hi)return false;
 }return true;
}
export function move(x,z,dx,dz){
 const nx=clamp(x+dx,BOUNDS[0],BOUNDS[1]);if(!blocked(nx,z)&&clearLine(x,z,nx,z,.45))x=nx;
 const nz=clamp(z+dz,BOUNDS[2],BOUNDS[3]);if(!blocked(x,nz)&&clearLine(x,z,x,nz,.45))z=nz;
 return [x,z];
}
export function inputVector(keys,yaw,lastAim,aim=false){
 const f=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'));
 const r=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'));
 let x=Math.sin(yaw)*f-Math.cos(yaw)*r,z=Math.cos(yaw)*f+Math.sin(yaw)*r;
 const mag=Math.max(1,Math.hypot(x,z));x/=mag;z/=mag;
 return {x,z,a:aim?yaw:Math.abs(x)+Math.abs(z)>.1?Math.atan2(x,z):lastAim,run:keys.has('ShiftLeft')||keys.has('ShiftRight')};
}
export function predict(p,input,dt,now,rtt,speedScale=1,ice=false){
 dt=clamp(dt,0,.1);const speed=(input.run?9:6)*speedScale;
 let vx=input.x*speed,vz=input.z*speed;
 if(ice){const a=1-Math.exp(-dt*2.7);p.slideX=(p.slideX||0)+(vx-(p.slideX||0))*a;p.slideZ=(p.slideZ||0)+(vz-(p.slideZ||0))*a;vx=p.slideX;vz=p.slideZ;}else{p.slideX=vx;p.slideZ=vz;}
 // Advance the local avatar immediately, then gently correct toward a bounded
 // estimate of server position. This is continuous-input prediction, not exact replay.
 const [nx,nz]=move(p.x,p.z,vx*dt,vz*dt);if(Math.abs(nx-p.x)<1e-8&&Math.abs(vx)>.1)p.slideX=0;if(Math.abs(nz-p.z)<1e-8&&Math.abs(vz)>.1)p.slideZ=0;p.x=nx;p.z=nz;
 const age=clamp((now-p.received+(rtt||0)*.5)/1000,0,.18);
 const [tx,tz]=move(p.tx,p.tz,vx*age,vz*age);
 const err=Math.hypot(tx-p.x,tz-p.z),ease=1-Math.exp(-dt*8);
 if(err>3.5){p.x=p.tx;p.z=p.tz;p.slideX=p.slideZ=0;}else [p.x,p.z]=move(p.x,p.z,(tx-p.x)*ease,(tz-p.z)*ease);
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
