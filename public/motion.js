// Continuous-input prediction mirrors server.py's axis collision and speed rules.
// The server remains authoritative; this module never sends positions or scores.
export const OBSTACLES=[[-28,-19,8,7],[28,-19,8,7],[-35,13,5,4],[35,5,5,4],[0,0,1.3,1.3],[-10,-24,5,4],[10,-24,5,4]];
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const angleDelta=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
export function move(x,z,dx,dz){
 const valid=(a,b)=>!OBSTACLES.some(([ox,oz,hx,hz])=>Math.abs(a-ox)<hx+.45&&Math.abs(b-oz)<hz+.45);
 const nx=clamp(x+dx,-43,43);if(valid(nx,z))x=nx;
 const nz=clamp(z+dz,-33,34);if(valid(x,nz))z=nz;
 return [x,z];
}
export function inputVector(keys,yaw,lastAim,aim=false){
 const f=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'));
 const r=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'));
 let x=Math.sin(yaw)*f-Math.cos(yaw)*r,z=Math.cos(yaw)*f+Math.sin(yaw)*r;
 const mag=Math.max(1,Math.hypot(x,z));x/=mag;z/=mag;
 return {x,z,a:aim?yaw:Math.abs(x)+Math.abs(z)>.1?Math.atan2(x,z):lastAim,run:keys.has('ShiftLeft')||keys.has('ShiftRight')};
}
export function predict(p,input,dt,now,rtt,speedScale=1){
 dt=clamp(dt,0,.1);const speed=(input.run?9:6)*speedScale;
 // Advance the local avatar immediately, then gently correct toward a bounded
 // estimate of server position. This is continuous-input prediction, not exact replay.
 [p.x,p.z]=move(p.x,p.z,input.x*speed*dt,input.z*speed*dt);
 const age=clamp((now-p.received+(rtt||0)*.5)/1000,0,.18);
 const [tx,tz]=move(p.tx,p.tz,input.x*speed*age,input.z*speed*age);
 const err=Math.hypot(tx-p.x,tz-p.z),ease=1-Math.exp(-dt*8);
 if(err>3.5){p.x=p.tx;p.z=p.tz;}else [p.x,p.z]=move(p.x,p.z,(tx-p.x)*ease,(tz-p.z)*ease);
 p.y+=(p.ty-p.y)*(1-Math.exp(-dt*18));p.a+=angleDelta(p.a,input.a)*(1-Math.exp(-dt*18));p.moving=Math.hypot(input.x,input.z)>.1;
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
