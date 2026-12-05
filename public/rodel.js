// rc.17 Rodelhang: free sleds in lobby and preparation and a snowy hill in the east infield of
// the sleigh track. hillHeight, hillSlope and sledVelocity are the same formulas as server.py;
// the numbers come from world-layout.json (scripts/make_world.py). Positions stay relative to
// the ground: only drawing, the camera and the sleds use the hill height.
import {WORLD} from './world-layout.js';
import {onPath} from './festive.js';
import {Mesh} from './engine.js';
import {partMatrix,avatarParts} from './avatar.js';
export const SLEDDING=WORLD.sledding,HILL=SLEDDING.hill,RACKS=SLEDDING.racks;
export function hillHeight(x,z){
 const [tx,tz]=HILL.top,u=tx-x,v=Math.abs(z-tz),hw=HILL.width/2,side=HILL.side;
 if(v>=hw+side||u>=HILL.length||u<=-HILL.plateau-HILL.back)return 0;
 const f=u>=0?(1+Math.cos(Math.PI*u/HILL.length))/2:u>=-HILL.plateau?1:(1+Math.cos(Math.PI*(-u-HILL.plateau)/HILL.back))/2;
 const g=v<=hw?1:(1+Math.cos(Math.PI*(v-hw)/side))/2;
 return HILL.height*f*g;
}
// Central differences (dh/dx, dh/dz); downhill is the negative gradient.
export function hillSlope(x,z,e=.05){return [(hillHeight(x+e,z)-hillHeight(x-e,z))/(2*e),(hillHeight(x,z+e)-hillHeight(x,z-e))/(2*e)];}
// Same rule as server.py: the velocity follows the input with `grip`, cleared paths slow the
// runners, the slope pulls downhill. Uphill the pull wins, so the way up is on foot.
export function sledVelocity(p,input,dt,speedScale=1){
 const top=(input.run?SLEDDING.sprint:SLEDDING.speed)*speedScale*(onPath(p.x,p.z)?SLEDDING.path:1),[gx,gz]=hillSlope(p.x,p.z),a=1-Math.exp(-dt*SLEDDING.grip);
 p.slideX=(p.slideX||0)+(input.x*top-gx*SLEDDING.pull-(p.slideX||0))*a;p.slideZ=(p.slideZ||0)+(input.z*top-gz*SLEDDING.pull-(p.slideZ||0))*a;
 return [p.slideX,p.slideZ];
}
// Hints use a small margin inside the server's reach, so "[ E ]" never shows where E does nothing.
export function rackNear(x,z,margin=.05){const r=SLEDDING.reach-margin;return RACKS.find(([rx,rz])=>(x-rx)**2+(z-rz)**2<r*r)||null;}
export const kmh=v=>Math.round(Math.max(0,v)*3.6);
// The line under the crosshair: on a sled (speed, getting off), beside a rack (taking one).
export function sledHint({x,z,sled=false,speed=0,busy=false,clear=()=>true}){
 if(sled){const up=hillHeight(x,z)>.3&&speed<1.5;return up?'⛰️ Bergauf geht es zu Fuß · [ E ] Absteigen':`🛷 ${kmh(speed)} km/h · Shift schneller · [ E ] Absteigen`;}
 const r=rackNear(x,z);if(!r||busy||!clear(r[0],r[1]))return '';
 return hillHeight(r[0],r[1])>2?'[ E ] Schlitten nehmen · ab den Rodelhang hinunter!':'[ E ] Schlitten nehmen';
}
// Nose down when the heading points downhill (partMatrix: positive pitch tips local +z down).
export function sledPitch(x,z,h){const [gx,gz]=hillSlope(x,z);return -Math.atan(gx*Math.sin(h)+gz*Math.cos(h));}
// A wooden toboggan: two runners curling up at the front, five slats, a red pull rope.
function toboggan(m,x,y,z,a=0){
 const c=Math.cos(a),s=Math.sin(a),at=(dx,dz)=>[x+dx*c+dz*s,z-dx*s+dz*c];
 for(const q of [-1,1]){const [rx,rz]=at(q*.24,.15);m.box(rx,y+.05,rz,.06,.07,1.2,'#7b4a2c',a);const [fx,fz]=at(q*.24,.78);m.cyl(fx,y+.16,fz,.09,.09,.06,'#7b4a2c',8);
  for(let i=0;i<3;i++){const [px,pz]=at(q*.24,-.25+i*.4);m.box(px,y+.15,pz,.05,.17,.05,'#6a3f25',a);}}
 for(let i=0;i<5;i++){const [px,pz]=at(0,-.3+i*.22);m.box(px,y+.25,pz,.6,.04,.16,i%2?'#c88d55':'#b77c47',a);}
 const [hx,hz]=at(0,.78);m.box(hx,y+.25,hz,.56,.05,.06,'#6a3f25',a);
 for(const q of [-1,1]){const [px,pz]=at(q*.2,.92);m.box(px,y+.32,pz,.03,.03,.32,'#c33a3f',a);}const [px,pz]=at(0,1.07);m.box(px,y+.32,pz,.44,.03,.03,'#c33a3f',a);
}
export function rodelMeshes(){
 const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 put('rodel:sled',m=>toboggan(m,0,0,0));
 put('rodel:shadow',m=>m.disk(0,0,.3,.42,.85,'#a9c2d2',14));
 return parts;
}
// Elf on a sled: the seated pose sits on the slats, the sled tips with the slope.
export const SLED_SEAT=-.40;
export function sledParts(p,t,add){
 const h=p.heading??p.a??0,g=p.ground||0,pitch=sledPitch(p.x,p.z,h);
 add('rodel:shadow',partMatrix(p.x,g+.06,p.z,h,0,0,1));
 add('rodel:sled',partMatrix(p.x,g+p.y,p.z,h,pitch,0,1));
 // rc.18 Doppelsitzer: with a passenger behind, the driver sits further forward (riderShift).
 const f=p.riderShift||0;
 avatarParts({...p,x:p.x+Math.sin(h)*f,z:p.z+Math.cos(h)*f,y:p.y+SLED_SEAT-Math.sin(pitch)*f,a:h,seat:'sled',tilt:pitch,item:'',toy:'',moving:false,animation:p.animation},t,add);
}
// The hill as one static, smoothly shaded snow mesh (vertex normals from the slope): a packed
// run down the middle, slightly bluer flanks, the rim sunk a little into the ground.
export function hillMesh(m){
 const [tx,tz]=HILL.top,hw=HILL.width/2+HILL.side,u0=-HILL.plateau-HILL.back,u1=HILL.length,du=1,dv=1;
 const nu=Math.ceil((u1-u0)/du),nv=Math.ceil(2*hw/dv),vert=(i,j)=>{
  const u=u0+(u1-u0)*i/nu,v=-hw+2*hw*j/nv,x=tx-u,z=tz+v,h=hillHeight(x,z),[gx,gz]=hillSlope(x,z),n=Math.hypot(gx,1,gz);
  const rim=i===0||j===0||i===nu||j===nv,run=Math.abs(v)<1.7&&u>-HILL.plateau-.5,k=Math.min(1,Math.hypot(gx,gz)*2.2);
  const col=run?[.8,.87,.94]:[.95-.13*k,.97-.09*k,1];
  return [x,rim?-.05:h+.04,z,-gx/n,1/n,-gz/n,...col];};
 for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const a=vert(i,j),b=vert(i+1,j),c=vert(i+1,j+1),d=vert(i,j+1);m.a.push(...a,...c,...b,...a,...d,...c);}
 // Two sled grooves down the run, a little darker than the packed snow.
 for(const q of [-.38,.38])for(let u=-HILL.plateau;u<HILL.length+1;u+=1){const p=(uu,o)=>{const x=tx-uu,z=tz+q+o;return [x,hillHeight(x,z)+.06,z];};m.quad(p(u,-.07),p(u+1,-.07),p(u+1,.07),p(u,.07),'#b9c9d8',[0,1,0]);}
}
// Racks, poles along the run, a lantern pair and the start arch at the top, a sign at the bottom.
// The top rack stands on the plateau behind the lanterns (make_world.py places it).
function rack(m,x,z){const y=hillHeight(x,z);
 for(const q of [-1,1])m.box(x+q*1.1,y+.6,z,.14,1.2,.14,'#6a4a35');m.box(x,y+1.15,z,2.4,.12,.16,'#7d5a40');m.box(x,y+1.24,z,2.5,.06,.24,'#eef6fb');
 for(let i=0;i<3;i++){const sx=x-.7+i*.7;m.box(sx,y+.6,z+.16,.5,1.15,.05,i===1?'#b77c47':'#c88d55');for(const q of [-1,1])m.box(sx+q*.2,y+.6,z+.22,.05,1.2,.06,'#7b4a2c');m.box(sx,y+1.08,z+.25,.42,.04,.05,'#c33a3f');}
}
function pole(m,x,z){const y=hillHeight(x,z);m.cyl(x,y+.35,z,.05,.05,.7,'#f4f6f8',5);m.cyl(x,y+.95,z,.05,.05,.5,'#c8363d',5);}
export function rodelWorld(m){
 hillMesh(m);for(const [x,z] of RACKS)rack(m,x,z);
 const [tx,tz]=HILL.top;for(let u=2;u<HILL.length;u+=4)for(const q of [-1,1])pole(m,tx-u,tz+q*(HILL.width/2-.6));
 for(const q of [-1,1]){const x=tx+.9,z=tz+q*2.2,y=hillHeight(x,z);m.cyl(x,y+1,z,.07,.07,2,'#35445c',6);m.box(x,y+2.1,z,.34,.4,.34,'#f9d381');m.cyl(x,y+2.4,z,.26,.02,.2,'#35445c',6);}
 // Start arch on the plateau: two striped posts and a line of pennants.
 {const x=tx-.2,y=hillHeight(x,tz);for(const q of [-1,1]){m.cyl(x,y+1.5,tz+q*3.2,.09,.09,3,'#f4f6f8',6);m.cyl(x,y+2.3,tz+q*3.2,.1,.1,.6,'#c8363d',6);}
  m.box(x,y+3.02,tz,.08,.08,6.5,'#5e3a2a');for(let i=0;i<11;i++){const z=tz-3+i*.6;m.tri([x,y+2.98,z-.22],[x,y+2.98,z+.22],[x,y+2.5,z],['#c8363d','#2f8a5a','#ffd46a'][i%3],[1,0,0]);}}
 // Sign at the bottom: post, board with a little sled and a snowy top.
 const [bx,bz]=RACKS[1],sx=bx-1.8,sz=bz-.4;m.box(sx,.9,sz,.14,1.8,.14,'#6a4a35');m.box(sx,1.75,sz,1.3,.7,.08,'#9b6a45');m.box(sx,2.13,sz,1.36,.1,.16,'#eef6fb');
 m.box(sx,1.62,sz+.05,.7,.06,.04,'#7b4a2c');m.box(sx,1.73,sz+.05,.6,.06,.04,'#c88d55');m.box(sx+.36,1.68,sz+.05,.06,.14,.04,'#7b4a2c');m.box(sx-.05,1.9,sz+.05,.3,.08,.04,'#c33a3f');
}
