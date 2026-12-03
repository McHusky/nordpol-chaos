// Original stylized low-poly Krampus for the private jump-scare (rc.7).
// Client-only: the server merely tells one player that it is their turn; this
// module builds the rigid parts once and poses them along a short timeline.
import {Mesh} from './engine.js';
import {partMatrix} from './avatar.js';
import {clearLine} from './motion.js';

export const KRAMPUS_SECONDS=2.7;
const FUR=['#33211d','#3f2a23','#2a1b18','#4a3027'];
const sub=(a,b)=>a.map((v,i)=>v-b[i]),len=a=>Math.hypot(...a),norm=a=>{const l=len(a)||1;return a.map(v=>v/l);};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
// Tapered tube between two points: horns, claws, ears, twigs.
function cone(m,from,to,r0,r1,color,n=6){
 const axis=norm(sub(to,from)),ref=Math.abs(axis[1])>.9?[1,0,0]:[0,1,0],u=norm(cross(axis,ref)),v=cross(axis,u);
 const ring=(c,r,i)=>{const a=i/n*Math.PI*2;return c.map((q,k)=>q+(u[k]*Math.cos(a)+v[k]*Math.sin(a))*r);};
 for(let i=0;i<n;i++){const a=ring(from,r0,i),b=ring(from,r0,i+1),c=ring(to,r1,i+1),d=ring(to,r1,i);m.quad(a,b,c,d,color);}
 if(r1>.0001)for(let i=0;i<n;i++)m.tri(to,ring(to,r1,i),ring(to,r1,i+1),color);
}
function curve(m,points,r0,r1,colors){
 for(let i=0;i<points.length-1;i++){const f=i/(points.length-1),g=(i+1)/(points.length-1);cone(m,points[i],points[i+1],r0+(r1-r0)*f,r0+(r1-r0)*g,colors[Math.min(colors.length-1,Math.floor(f*colors.length))],7);}
}
let seed=4242;const rand=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
function fur(m,x,y,z,rx,ry,rz,count){for(let i=0;i<count;i++){const a=rand()*Math.PI*2,b=(rand()-.5)*Math.PI*.9,s=.16+rand()*.14;m.smoothSphere(x+Math.cos(b)*Math.cos(a)*rx,y+Math.sin(b)*ry,z+Math.cos(b)*Math.sin(a)*rz,s,s*1.25,s,FUR[i%FUR.length],7,4);}}

export function krampusMeshes(){
 seed=4242;const parts=new Map(),put=(k,fn)=>{const m=new Mesh();fn(m);parts.set('krampus:'+k,m);};
 put('body',m=>{
  m.smoothSphere(0,1.5,0,.66,.74,.5,FUR[0],12,7);m.smoothSphere(0,1.38,.24,.46,.52,.3,'#5c3b2d',10,6);
  fur(m,0,1.5,0,.6,.66,.46,22);m.smoothSphere(0,.98,0,.52,.36,.42,FUR[2],10,5);fur(m,0,.98,0,.5,.3,.4,10);
  m.cyl(0,1.04,0,.55,.55,.09,'#5a3d22',14);m.box(0,1.04,.55,.2,.16,.05,'#c9a24a');
  for(const [x,z] of [[-.36,.36],[.38,.32],[0,.5]]){m.cyl(x,.86,z,.08,.14,.22,'#d2a23c',10);m.cyl(x,.99,z,.04,.04,.05,'#8c6a2a',6);m.smoothSphere(x,.73,z,.04,.04,.04,'#5b4320',5,3);}
  // A rusty chain slung from the left shoulder to the right hip.
  for(let i=0;i<14;i++){const f=i/13,x=-.55+f*1.05,y=2.0-f*1.0,z=.47+Math.sin(f*Math.PI)*.12;m.box(x,y,z,.14,.06,.05,i%2?'#8d9099':'#6e717b',i%2?.7:-.7);}
 });
 put('head',m=>{
  m.smoothSphere(0,.34,0,.37,.36,.35,'#3c2420',12,7);fur(m,0,.32,-.05,.34,.3,.3,10);
  m.smoothSphere(0,.24,.27,.23,.17,.2,'#6e3a30',10,6);m.smoothSphere(0,.30,.44,.07,.06,.05,'#2a1715',6,4);
  m.box(0,.47,.26,.5,.07,.12,'#2a1715');// heavy brow
  for(const q of [-1,1]){
   cone(m,[q*.3,.42,-.02],[q*.62,.56,-.1],.1,.01,'#5c342b',6);// pointed ear
   curve(m,[[q*.17,.6,.0],[q*.27,.92,-.1],[q*.42,1.18,-.26],[q*.62,1.33,-.48],[q*.8,1.34,-.7],[q*.92,1.24,-.86]],.12,.012,['#e7d7b4','#cdb991','#a8916c','#7f6b4f']);
   for(let r=0;r<4;r++)m.cyl(q*(.2+r*.07),.66+r*.17,-.04-r*.06,.11-r*.018,.11-r*.018,.03,'#bba47c',8);
  }
  fur(m,0,.02,.18,.22,.12,.14,8);// shaggy beard
 });
 put('eyes',m=>{for(const q of [-1,1]){m.smoothSphere(q*.13,.38,.3,.075,.055,.05,'#ffd34d',8,5);m.smoothSphere(q*.13,.38,.345,.026,.045,.012,'#d9481f',6,4);}});
 put('jaw',m=>{
  m.smoothSphere(0,-.02,.17,.2,.08,.17,'#5a2f27',10,5);
  for(let i=0;i<5;i++)cone(m,[-.12+i*.06,.02,.3-Math.abs(i-2)*.03],[-.12+i*.06,.1,.31-Math.abs(i-2)*.03],.022,.002,'#f6efd9',4);
  // The infamous long tongue, lolling forward and down.
  const tongue=[[0,.02,.22],[0,-.04,.36],[.02,-.16,.46],[.05,-.32,.5],[.03,-.48,.48],[-.01,-.6,.42]];
  for(let i=0;i<tongue.length;i++){const [x,y,z]=tongue[i],w=.1-i*.008;m.smoothSphere(x,y,z,w,.06,.08,i%2?'#c32f47':'#d2405a',8,4);}
 });
 put('arm',m=>{
  m.smoothSphere(0,-.2,0,.22,.32,.22,FUR[1],10,6);fur(m,0,-.25,0,.18,.26,.18,6);
  m.smoothSphere(0,-.66,.04,.15,.3,.15,FUR[3],8,5);m.smoothSphere(0,-.98,.08,.14,.13,.12,'#2b1a17',8,5);
  for(const q of [-1,0,1])cone(m,[q*.07,-1.04,.14],[q*.1,-1.2,.3],.035,.004,'#eadfc4',5);
 });
 put('rod',m=>{for(let i=0;i<9;i++){const a=(i-4)*.09,b=(i%3-1)*.06;cone(m,[0,-.95,.15],[Math.sin(a)*.55,-.55+Math.cos(a)*.3,.55+b+Math.cos(a)*.7],.025,.008,i%2?'#6e4b33':'#7d5a3c',4);}m.cyl(0,-.95,.15,.07,.07,.12,'#a3262f',8);});
 put('leg',m=>{
  m.smoothSphere(0,-.18,.04,.22,.3,.24,FUR[0],10,6);fur(m,0,-.2,.04,.2,.24,.2,6);
  m.smoothSphere(0,-.55,-.1,.12,.24,.12,FUR[2],8,5);m.smoothSphere(0,-.82,.02,.09,.14,.09,FUR[1],8,4);
  m.cyl(0,-.91,.06,.1,.12,.1,'#171010',8);m.box(0,-.93,.15,.05,.08,.12,'#0f0a0a');
 });
 put('shadow',m=>m.disk(0,0,0,.9,.75,'#1a1220',16));
 return parts;
}

const ease=t=>1-Math.pow(1-Math.max(0,Math.min(1,t)),3);
// Pose a Krampus whose timeline started `age` seconds ago. State: {x,z,a,age}.
export function krampusParts(k,t,add){
 const age=k.age,rise=ease(age/.32),leave=Math.max(0,(age-1.75)/(KRAMPUS_SECONDS-1.75)),roar=age>.3&&age<1.8?1:0;
 const turn=ease(leave*2.2)*Math.PI,a=k.a+turn,c=Math.cos(a),s=Math.sin(a);
 const run=leave*5.5*leave,sink=Math.max(0,(age-KRAMPUS_SECONDS+.35)/.35);
 const x=k.x+Math.sin(a)*run,z=k.z+Math.cos(a)*run;
 const pop=age<.45?Math.sin(Math.min(1,age/.45)*Math.PI)*.35:0;
 const y=-2.9*(1-rise)+pop-2.4*sink*sink;
 const shake=roar*Math.sin(t*55)*.03,breath=Math.sin(t*3.2)*.03;
 const scale=Math.max(.01,1.08+.17*rise-.4*sink);
 const lean=roar*.28+(leave>0?.22:0),phase=t*13;
 const place=(key,dx,dy,dz,pitch=0,roll=0,yaw=0)=>add('krampus:'+key,partMatrix(x+(dx*c+dz*s)*scale,y+dy*scale,z+(-dx*s+dz*c)*scale,a+yaw,pitch,roll,scale));
 add('krampus:shadow',partMatrix(x,.07,z,a,0,0,Math.max(.05,rise*(1-sink))));
 for(const side of [-1,1]){const step=leave>0?Math.sin(phase+(side>0?Math.PI:0))*.7:roar*.12*side;place('leg',side*.26,.98,0,step,side*.06);}
 place('body',0,breath+shake,0,lean*.5,shake*2);
 const neckY=2.08+breath,headPitch=-lean*.6+roar*(-.18+Math.sin(t*9)*.05),headRoll=shake*4;
 place('head',0,neckY,.12+lean*.4,headPitch,headRoll);place('eyes',0,neckY,.12+lean*.4,headPitch,headRoll);
 place('jaw',0,neckY+.18,.12+lean*.4,headPitch+roar*(.5+Math.sin(t*24)*.12),headRoll);
 for(const side of [-1,1]){
  const raise=roar*(1.15+Math.sin(t*11+side)*.12),swing=leave>0?Math.sin(phase+(side<0?Math.PI:0))*.9:0;
  place('arm',side*.66,1.9+breath,0,-raise*.85+swing-.15,side*(.35+raise*.75));
  if(side>0)place('rod',side*.66,1.9+breath,0,-raise*.85+swing-.15,side*(.35+raise*.75));
 }
}
// rc.9: the roaming Krampus everyone sees. k = {x,z,a,age,speed,sink}: he climbs out of
// the snow (age < 1.2 s), stalks with a swinging rod and sinks away again (sink 0..1).
export const ROAM_RISE=1.2;
export function krampusRoamParts(k,t,add){
 const rise=ease(Math.min(1,k.age/ROAM_RISE)),sink=Math.max(0,Math.min(1,k.sink||0)),a=k.a,c=Math.cos(a),s=Math.sin(a);
 const speed=Math.max(0,Math.min(1.4,(k.speed||0)/6.8)),phase=t*(5+6*speed),stride=.75*speed;
 const bob=Math.abs(Math.sin(phase))*.09*speed,breath=Math.sin(t*3.2)*.03,scale=1.12;
 const y=-2.9*(1-rise)-2.6*sink*sink+bob,lean=.22*speed+(rise<1?.15:0);
 const place=(key,dx,dy,dz,pitch=0,roll=0,yaw=0)=>add('krampus:'+key,partMatrix(k.x+(dx*c+dz*s)*scale,y+dy*scale,k.z+(-dx*s+dz*c)*scale,a+yaw,pitch,roll,scale));
 add('krampus:shadow',partMatrix(k.x,.07,k.z,a,0,0,Math.max(.05,rise*(1-sink))));
 for(const side of [-1,1])place('leg',side*.26,.98,0,Math.sin(phase+(side>0?Math.PI:0))*stride,side*.06);
 place('body',0,breath,0,lean*.5,Math.sin(phase)*.04*speed);
 const neckY=2.08+breath,headPitch=-lean*.5+Math.sin(t*1.7)*.06,growl=speed<.2?Math.max(0,Math.sin(t*2.3))*.25:.08;
 place('head',0,neckY,.12+lean*.4,headPitch);place('eyes',0,neckY,.12+lean*.4,headPitch);place('jaw',0,neckY+.18,.12+lean*.4,headPitch+growl);
 for(const side of [-1,1]){
  const swing=Math.sin(phase+(side<0?Math.PI:0))*.8*speed,threat=speed<.2?.6:0;
  place('arm',side*.66,1.9+breath,0,swing-.15-threat*(side>0?1:0),side*.35);
  if(side>0)place('rod',side*.66,1.9+breath,0,swing-.15-threat,side*.35);
 }
}
// Spawn the monster diagonally in front of the player (inside the camera view, not
// hidden behind the own elf), facing back towards the camera.
export function krampusSpawn(own,yaw){
 const face=(x,z)=>Math.atan2(own.x-Math.sin(yaw)*3-x,own.z-Math.cos(yaw)*3-z);
 for(const d of [3.1,2.5,1.9])for(const off of [.55,-.55,.3,-.3,0]){const a=yaw+off,x=own.x+Math.sin(a)*d,z=own.z+Math.cos(a)*d;if(clearLine(own.x,own.z,x,z,.35))return {x,z,a:face(x,z),age:0};}
 const x=own.x+Math.sin(yaw)*1.6,z=own.z+Math.cos(yaw)*1.6;return {x,z,a:face(x,z),age:0};
}
