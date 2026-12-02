// Independent, frame-rate-stable orbit camera. No acceleration or input smoothing
// on yaw: the view and the movement direction respond to the same mouse input.
import {WORLD} from './world-layout.js';
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
const CAMERA_SOLIDS=[...WORLD.walls,...WORLD.props].map(([x,z,w,d,h])=>[x,z,w/2,d/2,h]);
export function orbitInput(yaw,pitch,dx,dy,sensitivity=1,invert=false){
 return [wrap(yaw-clamp(dx,-240,240)*.0028*sensitivity),clamp(pitch+clamp(dy,-240,240)*.0028*sensitivity*(invert?-1:1),-.32,.91)];
}
// Sweep an approximate camera sphere along the full 3D view ray, testing each
// solid only once. Low furniture below the ray no longer forces an abrupt zoom.
export function cameraClearance(origin,direction,maxDistance){
 let nearest=maxDistance;const [px,py,pz]=origin,[dx,dy,dz]=direction;
 for(const [x,z,hx,hz,h] of CAMERA_SOLIDS){
  let lo=0,hi=nearest;
  for(const [p,d,min,max] of [[px,dx,x-hx-.22,x+hx+.22],[py,dy,-.22,h+.22],[pz,dz,z-hz-.22,z+hz+.22]]){
   if(Math.abs(d)<1e-10){if(p<min||p>max){lo=Infinity;break;}}
   else{const a=(min-p)/d,b=(max-p)/d;lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));if(lo>hi)break;}
  }
  if(lo<=hi&&hi>=0)nearest=Math.max(.24,lo-.08);
 }
 return nearest;
}
export function orbitCamera(previous,p,yaw,pitch,zoom,indoor,dt){
 const d=clamp(zoom,3.8,11),length=indoor?Math.min(d,5.4):d;
 const targetY=p.y+1.48,at=[p.x,targetY,p.z];
 const cp=Math.cos(pitch),direction=[-Math.sin(yaw)*cp,Math.sin(pitch),-Math.cos(yaw)*cp];
 const maxDistance=direction[1]<0?Math.min(length,(targetY-.38)/(-direction[1])):indoor&&direction[1]>0?Math.min(length,Math.max(.24,(5.1-targetY)/direction[1])):length;
 const safe=cameraClearance(at,direction,Math.max(.24,maxDistance));
 const teleported=!previous||Math.hypot(previous.x-p.x,previous.z-p.z)>3;
 const distance=teleported?safe:Math.min(safe,previous.distance+(safe-previous.distance)*(1-Math.exp(-dt*9)));
 const eye=[at[0]+direction[0]*distance,Math.max(.38,at[1]+direction[1]*distance),at[2]+direction[2]*distance];
 return {x:p.x,z:p.z,distance,eye,at};
}
export function aimPoint(p,yaw){return [p.x+Math.sin(yaw)*9,p.y+1.12,p.z+Math.cos(yaw)*9];}
