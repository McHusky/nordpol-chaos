// rc.18 Party-Gaudi: the snowball cannon on the plaza, slippery ice patches on the paths, the
// Doppelsitzer (a second elf rides behind a sledding one) and the hints for them. The numbers
// live in world-layout.json ('gaudi', written by scripts/make_world.py); server.py uses the same.
import {WORLD} from './world-layout.js';
import {Mesh} from './engine.js';
import {partMatrix,avatarParts} from './avatar.js';
import {SLED_SEAT,sledPitch} from './rodel.js';
export const GAUDI=WORLD.gaudi,CANNON=GAUDI.cannon,ICE_PATCHES=GAUDI.ice,SLIP=GAUDI.slip,RIDE=GAUDI.ride;
export const onPatch=(x,z)=>ICE_PATCHES.some(([px,pz,rx,rz])=>((x-px)/rx)**2+((z-pz)/rz)**2<=1);

// A cylinder between two points (any direction) with radii r0 at a and r1 at b.
function tube(m,a,b,r0,r1,c,n=12,caps=true){
 const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],l=Math.hypot(...d),w=d.map(v=>v/l),up=Math.abs(w[1])<.9?[0,1,0]:[1,0,0];
 const cr=(p,q)=>[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]],nz=v=>{const k=Math.hypot(...v)||1;return v.map(x=>x/k);};
 const u=nz(cr(w,up)),v=cr(u,w),ring=(o,r,i)=>{const t=i/n*Math.PI*2,cs=Math.cos(t),sn=Math.sin(t);return [o[0]+(u[0]*cs+v[0]*sn)*r,o[1]+(u[1]*cs+v[1]*sn)*r,o[2]+(u[2]*cs+v[2]*sn)*r];};
 for(let i=0;i<n;i++){const t=(i+.5)/n*Math.PI*2,nn=[u[0]*Math.cos(t)+v[0]*Math.sin(t),u[1]*Math.cos(t)+v[1]*Math.sin(t),u[2]*Math.cos(t)+v[2]*Math.sin(t)];
  m.quad(ring(a,r0,i),ring(a,r0,i+1),ring(b,r1,i+1),ring(b,r1,i),c,nn);
  if(caps){m.tri(a,ring(a,r0,i+1),ring(a,r0,i),c,w.map(x=>-x));m.tri(b,ring(b,r1,i),ring(b,r1,i+1),c,w);}}
}
// The cannon in local coordinates, facing +z: a wooden carriage on two wheels with a pile of
// snowballs, and a candy-striped barrel (its own part, origin at the trunnions, raised 18°).
export const CANNON_PIVOT=[0,.82,-.05],CANNON_TILT=.31;
export function cannonBase(m){
 for(const q of [-1,1]){m.box(q*.3,.55,-.05,.1,.5,1.05,'#6e4630');m.box(q*.3,.84,-.05,.12,.08,.22,'#2d2f36');
  tube(m,[q*.36,.42,.18],[q*.52,.42,.18],.42,.42,'#8a5a3c',14);tube(m,[q*.355,.42,.18],[q*.525,.42,.18],.44,.44,'#c8323f',14,false);
  tube(m,[q*.52,.42,.18],[q*.6,.42,.18],.1,.1,'#e3b341',8);}
 tube(m,[-.62,.42,.18],[.62,.42,.18],.05,.05,'#2d2f36',6);m.box(0,.3,-.5,.5,.12,.5,'#5a3a28');m.box(0,.12,-.72,.18,.24,.18,'#5a3a28');
}
export function cannonBarrel(m){
 const at=(s,r=0)=>[0,Math.sin(CANNON_TILT)*s,Math.cos(CANNON_TILT)*s];
 tube(m,at(-.42),at(.95),.27,.21,'#c8323f',16);
 for(const s of [-.25,.12,.5])tube(m,at(s),at(s+.14),.275-(s+.42)*.044,.27-(s+.42)*.044,'#f4f0e6',16,false);
 tube(m,at(.95),at(1.08),.25,.25,'#e3b341',16);tube(m,at(-.5),at(-.42),.2,.27,'#2d2f36',16);m.smoothSphere(...at(-.56),.1,.1,.1,'#e3b341',8,5);
 m.smoothSphere(...at(1.02),.17,.17,.17,'#f4f8fc',8,5);
}
export function gaudiMeshes(){
 const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 put('cannon:base',cannonBase);put('cannon:barrel',cannonBarrel);
 return parts;
}
// view: {aim, age} (age: seconds since the last shot). The barrel kicks back after a shot.
export function cannonParts(view,add){
 const [x,z]=CANNON.pos,a=view?.aim??Math.PI*.15,age=view?.age??99,kick=age<.45?.28*(1-age/.45)**2:0;
 add('cannon:base',partMatrix(x,0,z,a,0,0,1));
 const s=Math.sin(a),c=Math.cos(a),back=kick*Math.cos(CANNON_TILT),[px,py,pz]=CANNON_PIVOT;
 add('cannon:barrel',partMatrix(x+s*(pz-back)+c*px,py-kick*Math.sin(CANNON_TILT),z+c*(pz-back)-s*px,a,0,0,1));
}
// Static parts: a pile of snowballs beside the cannon and the ice patches on the paths (a snow
// rim, bluish ice, a lighter middle and a few bright streaks).
export function gaudiWorld(m){
 const [cx,cz]=CANNON.pos;for(const [x,y,z] of [[.95,.16,-.8],[1.27,.16,-.8],[1.11,.16,-1.08],[1.11,.38,-.9]])m.smoothSphere(cx+x,y,cz+z,.16,.16,.16,'#f4f8fc',8,5);
 for(const [x,z,rx,rz] of ICE_PATCHES){
  m.disk(x,.041,z,rx+.28,rz+.28,'#e6f1f8',24);m.disk(x,.048,z,rx,rz,'#a9d3ea',24);m.disk(x,.052,z,rx*.7,rz*.7,'#c6e5f4',20);
  for(let i=0;i<3;i++){const a=.6+i*.9,l=Math.min(rx,rz)*.55,cx=x+(i-1)*rx*.28,cz=z+(1-i)*rz*.2,dx=Math.cos(a)*l,dz=Math.sin(a)*l,ox=-Math.sin(a)*.05,oz=Math.cos(a)*.05;
   m.quad([cx-dx-ox,.056,cz-dz-oz],[cx-dx+ox,.056,cz-dz+oz],[cx+dx+ox,.056,cz+dz+oz],[cx+dx-ox,.056,cz+dz-oz],'#f4fbff',[0,1,0]);}
 }
}
// Doppelsitzer: the driver slides forward on the sled, the passenger sits behind them.
export const RIDE_SEATS=Object.freeze({front:RIDE.front,back:RIDE.front-RIDE.back});
export function passengerParts(p,d,t,add){
 const h=d.heading??d.a??0,g=d.ground||0,s=RIDE_SEATS.back,pitch=sledPitch(d.x,d.z,h);
 avatarParts({...p,x:d.x+Math.sin(h)*s,z:d.z+Math.cos(h)*s,y:(d.y||0)+SLED_SEAT-Math.sin(pitch)*s,ground:g,a:h,seat:'sled',tilt:pitch,item:'',toy:'',moving:false,emote:p.emote,animation:p.animation},t,add);
}
// Puts every passenger where the sled carries it (after all actors moved this frame).
export function placePassengers(actors){
 for(const p of actors.values())p.carrying=false;
 for(const p of actors.values()){const d=p.ride&&actors.get(p.ride);p.riding=d&&d.sledding?d:null;if(!p.riding)continue;
  const h=d.heading??d.a??0;p.x=d.x-Math.sin(h)*RIDE.back;p.z=d.z-Math.cos(h)*RIDE.back;p.y=d.y||0;p.a=h;p.heading=h;p.ground=d.ground||0;p.speed=d.speed||0;p.moving=false;d.carrying=true;d.riderShift=RIDE_SEATS.front;}
 for(const p of actors.values())if(!p.carrying)p.riderShift=0;
}
// The hint line in lobby and preparation: riding, the cannon, a sled to hop on.
export function gaudiHint({x,z,riding=false,busy=false,item='',sledding=false,cannon=null,sleds=[],clear=()=>true}){
 if(riding)return '🛷 Doppelsitzer! F = Schneeball werfen · [ E ] Abspringen';
 if(busy||sledding)return '';
 const [cx,cz]=CANNON.pos;
 // The cannon is an obstacle itself: the line of sight ends at its side (like the server's ignore_end).
 const dc=Math.hypot(x-cx,z-cz);
 if(dc<=CANNON.reach&&clear(cx+(x-cx)/(dc||1)*.75,cz+(z-cz)/(dc||1)*.75)){if(item)return '💥 Schneeballkanone · erst die Hände frei machen';const wait=CANNON.cooldown-(cannon?.age??99);return wait>0?`💥 Die Kanone lädt nach … ${Math.ceil(wait)} s`:'💥 [ E ] Schneeballkanone abfeuern · sie zielt, wohin du schaust';}
 if(!item&&sleds.some(d=>!d.carrying&&Math.hypot(d.x-x,d.z-z)<=RIDE.reach&&clear(d.x,d.z)))return '🛷 [ E ] Hinten aufspringen · Doppelsitzer';
 return '';
}
