// rc.11: Santa, his reindeer, racing sleighs and the throwing fir. Original procedural
// low-poly models, built once as rigid parts and posed per frame (thin instances), like
// krampus.js. Everything here is visual; positions and scores come from the server.
import {Mesh} from './engine.js';
import {partMatrix} from './avatar.js';

const sub=(a,b)=>a.map((v,i)=>v-b[i]),norm=a=>{const l=Math.hypot(...a)||1;return a.map(v=>v/l);};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
// Tapered tube between two points (antlers, runners, hat, flag pole).
export function tube(m,from,to,r0,r1,color,n=6){
 const axis=norm(sub(to,from)),ref=Math.abs(axis[1])>.9?[1,0,0]:[0,1,0],u=norm(cross(axis,ref)),v=cross(axis,u);
 const ring=(c,r,i)=>{const a=i/n*Math.PI*2;return c.map((q,k)=>q+(u[k]*Math.cos(a)+v[k]*Math.sin(a))*r);};
 for(let i=0;i<n;i++)m.quad(ring(from,r0,i),ring(from,r0,i+1),ring(to,r1,i+1),ring(to,r1,i),color);
 if(r1>.0001)for(let i=0;i<n;i++)m.tri(to,ring(to,r1,i),ring(to,r1,i+1),color);
}
function path(m,points,r,color,n=6){for(let i=0;i<points.length-1;i++)tube(m,points[i],points[i+1],r,r,color,n);}
const RED='#c4252f',RED_DARK='#9e1d27',FUR='#f7f4ee',GOLD='#f2c14e',BOOT='#2a2226',SKIN='#f1c19c';
const DEER='#8a5a3b',DEER_LIGHT='#c9a27a',ANTLER='#dcc49c',HARNESS='#c2303b';

export function santaMeshes(){
 const parts=new Map(),put=(k,fn)=>{const m=new Mesh();fn(m);parts.set('santa:'+k,m);};
 put('body',m=>{
  for(const q of [-1,1]){m.smoothSphere(q*.23,.12,.06,.17,.13,.27,BOOT,10,5);m.smoothSphere(q*.23,.3,0,.15,.16,.15,BOOT,9,5);m.smoothSphere(q*.22,.5,0,.17,.24,.17,RED_DARK,9,5);}
  m.smoothSphere(0,1.12,0,.64,.6,.54,RED,14,8);// round belly
  m.smoothSphere(0,.68,0,.62,.11,.53,FUR,14,4);// fur hem
  m.smoothSphere(0,1.04,0,.655,.1,.555,'#231c20',14,4);// belt
  m.box(0,1.04,.55,.26,.2,.06,GOLD);m.box(0,1.04,.575,.13,.1,.03,'#231c20');
  m.box(0,1.2,.47,.13,.9,.12,FUR);for(const y of [1.35,1.52])m.smoothSphere(0,y,.53,.04,.04,.03,GOLD,6,4);
  m.smoothSphere(0,1.64,0,.46,.12,.42,FUR,12,4);// collar
  m.smoothSphere(-.5,.55,-.35,.38,.42,.34,'#7a4f2c',10,6);m.smoothSphere(-.5,.93,-.35,.16,.1,.16,'#5c3a22',8,4);// gift sack
  for(const [x,z,c] of [[-.62,-.3,'#3aa572'],[-.42,-.42,'#2f7fd1']]){m.box(x,1.02,z,.22,.22,.22,c,.4);m.box(x,1.02,z,.05,.23,.23,GOLD,.4);}
 });
 put('head',m=>{
  m.smoothSphere(0,.22,.02,.26,.27,.25,SKIN,12,7);
  for(const q of [-1,1]){m.smoothSphere(q*.15,.17,.19,.07,.06,.04,'#f09a8f',7,4);m.smoothSphere(q*.09,.27,.22,.035,.045,.02,'#2a2430',6,4);m.smoothSphere(q*.1,.34,.2,.075,.03,.04,FUR,6,3);}
  m.smoothSphere(0,.2,.27,.075,.07,.07,'#e8857a',8,5);// nose
  m.smoothSphere(0,-.02,.14,.31,.34,.24,FUR,12,7);// beard
  m.smoothSphere(0,-.22,.13,.2,.18,.16,FUR,10,5);
  for(const q of [-1,1])m.smoothSphere(q*.11,.12,.27,.12,.05,.06,FUR,8,4);// moustache
  m.smoothSphere(0,.43,0,.3,.07,.29,FUR,12,4);// hat brim
  tube(m,[0,.46,0],[-.06,.72,-.06],.28,.2,RED,10);tube(m,[-.06,.72,-.06],[-.3,.86,-.26],.2,.07,RED,10);
  m.smoothSphere(-.33,.84,-.29,.1,.1,.1,FUR,8,5);
 });
 put('arm',m=>{m.smoothSphere(0,-.24,0,.17,.3,.17,RED,10,6);m.smoothSphere(0,-.54,0,.15,.08,.15,FUR,10,4);m.smoothSphere(0,-.67,.02,.12,.12,.11,BOOT,8,5);});
 // Checkered flag: the pole continues the arm beyond the hand, the cloth hangs outwards
 // in the arm's own x-y plane, so it faces the racers whenever the arm is raised.
 put('flag',m=>{tube(m,[0,-.58,.04],[0,-1.8,.04],.025,.025,'#6b4a33',6);
  for(let i=0;i<4;i++)for(let j=0;j<3;j++){const x0=.03+i*.15,x1=x0+.15,y0=-1.78+j*.15,y1=y0+.15,c=(i+j)%2?'#1c1c22':'#ffffff';
   m.quad([x0,y0,.04],[x1,y0,.04],[x1,y1,.04],[x0,y1,.04],c,[0,0,1]);m.quad([x0,y0,.04],[x0,y1,.04],[x1,y1,.04],[x1,y0,.04],c,[0,0,-1]);}});
 put('shadow',m=>m.disk(0,0,0,.8,.7,'#1a1220',16));
 return parts;
}

export function reindeerMeshes(){
 const parts=new Map(),put=(k,fn)=>{const m=new Mesh();fn(m);parts.set('deer:'+k,m);};
 put('body',m=>{
  m.smoothSphere(0,1.05,0,.3,.33,.62,DEER,12,7);m.smoothSphere(0,.93,.04,.24,.2,.5,DEER_LIGHT,10,5);
  m.smoothSphere(0,1.3,.5,.16,.3,.17,DEER,10,6);// neck
  m.smoothSphere(0,1.16,-.6,.09,.11,.07,FUR,7,4);// tail
  m.smoothSphere(0,1.08,.28,.32,.11,.13,HARNESS,12,4);m.smoothSphere(0,1.08,-.18,.32,.11,.13,HARNESS,12,4);
  for(const q of [-1,1])for(const z of [.28,-.18])m.smoothSphere(q*.31,1.0,z,.06,.06,.06,GOLD,7,4);
 });
 put('head',m=>{
  m.smoothSphere(0,.04,.12,.15,.15,.24,DEER,10,6);m.smoothSphere(0,-.02,.33,.1,.1,.12,DEER_LIGHT,9,5);
  for(const q of [-1,1]){m.smoothSphere(q*.1,.1,.24,.03,.035,.02,'#1d1717',6,4);m.smoothSphere(q*.17,.14,.02,.1,.04,.05,DEER,7,4);
   path(m,[[q*.07,.16,.02],[q*.18,.42,-.04],[q*.3,.64,-.12],[q*.28,.82,-.22]],.03,ANTLER);tube(m,[q*.18,.42,-.04],[q*.3,.48,.12],.025,.012,ANTLER);tube(m,[q*.27,.6,-.1],[q*.44,.72,-.02],.022,.01,ANTLER);}
 });
 put('nose',m=>m.smoothSphere(0,-.01,.46,.065,.06,.055,'#2a1a1a',8,5));
 put('rudolph',m=>m.smoothSphere(0,-.01,.47,.075,.07,.065,'#ff2433',8,5));
 put('leg',m=>{m.smoothSphere(0,-.2,0,.09,.26,.1,DEER,8,5);m.smoothSphere(0,-.62,0,.055,.24,.06,DEER,7,4);m.smoothSphere(0,-.9,.02,.065,.06,.075,'#2d2321',7,4);});
 return parts;
}

// Racing sleigh: red tub with gold trim and curled runners, seat top at 0.8 m (the elf sits
// with the bench pose), shafts reaching forward to the reindeer pair.
function sleighBody(m,big=false){
 const w=big?1.5:1.18,len=big?2.7:2.2,back=-len/2,front=len/2;
 for(const q of [-1,1]){const x=q*w*.46;
  path(m,[[x,.06,back-.15],[x,.04,back+.3],[x,.04,front-.2],[x,.16,front+.1],[x,.42,front+.2],[x,.6,front+.05],[x,.52,front-.12]],.045,GOLD,6);
  for(const z of [back+.4,front-.45])tube(m,[x,.05,z],[x*.9,.3,z],.035,.035,GOLD,5);
  tube(m,[x*.55,.62,front-.2],[x*.6,.66,front+1.55],.03,.03,'#6b4a33',5);// shaft
 }
 m.box(0,.48,-.05,w,.42,len*.86,RED);m.smoothSphere(0,.58,front-.32,w*.5,.36,.36,RED,12,6);
 m.box(0,.98,back+.16,w*1.02,.86,.24,RED);m.smoothSphere(0,1.38,back+.16,w*.53,.1,.15,GOLD,12,4);
 for(const q of [-1,1]){m.box(q*w*.51,.74,-.05,.06,.5,len*.84,RED_DARK);m.box(q*w*.52,.97,-.05,.07,.06,len*.84,GOLD);m.smoothSphere(q*w*.52,1.02,front-.3,.08,.08,.08,GOLD,7,4);}
 m.box(0,.73,-.15,w*.86,.1,len*.46,'#2f6f4e');// seat cushion, top at about 0.78
 if(big){m.smoothSphere(0,1.15,back+.62,.5,.48,.42,'#7a4f2c',10,6);for(const [x,y,c] of [[-.2,1.55,'#3aa572'],[.18,1.5,'#2f7fd1'],[0,1.68,'#e04a5b']]){m.box(x,y,back+.6,.3,.3,.3,c,.5);m.box(x,y,back+.6,.07,.31,.31,GOLD,.5);}}
}
export function sleighMeshes(){
 const parts=new Map(),put=(k,fn)=>{const m=new Mesh();fn(m);parts.set('sleigh:'+k,m);};
 put('body',m=>sleighBody(m));put('big',m=>sleighBody(m,true));
 // Distant sleighs: one mesh with the tub and two simplified reindeer.
 put('far',m=>{m.box(0,.5,0,1.2,.6,2.1,RED);m.box(0,.98,-.95,1.2,.8,.24,RED);m.box(0,.08,0,1.2,.08,2.3,GOLD);for(const q of [-1,1]){m.smoothSphere(q*.42,1.02,2.05,.26,.3,.55,DEER,8,4);m.smoothSphere(q*.42,1.5,2.55,.13,.15,.2,DEER,6,4);for(const z of [1.7,2.4])m.box(q*.42,.45,z,.12,.9,.12,DEER);}});
 put('shadow',m=>m.disk(0,0,0,1,1.9,'#1a1220',16));
 return parts;
}
export function firMeshes(){
 const parts=new Map(),m=new Mesh();
 m.cyl(0,-.7,0,.1,.08,.4,'#6e4b35',7);
 for(let i=0;i<3;i++){const y=-.55+i*.48,r=.62-i*.17;m.cyl(0,y+.3,0,r,.05,.75,i%2?'#2f7a5c':'#2a6f53',9);m.cyl(0,y+.48,0,r*.8,.03,.4,'#e8f3f8',9);}
 parts.set('fir:tree',m);return parts;
}

const clamp01=v=>Math.max(0,Math.min(1,v));
// Santa standing at (x,z) facing a. pose: wave (free phases), flag (race starter), judge,
// cheer (rc.12 award ceremony: both arms up, waving in turn).
export function santaParts(s,t,add){
 const c=Math.cos(s.a),sn=Math.sin(s.a),breath=Math.sin(t*2.2)*.02,laugh=s.pose==='wave'||s.pose==='cheer'?Math.max(0,Math.sin(t*1.3))*.03:0;
 const place=(key,dx,dy,dz,pitch=0,roll=0)=>add('santa:'+key,partMatrix(s.x+dx*c+dz*sn,dy,s.z-dx*sn+dz*c,s.a,pitch,roll,1.12));
 add('santa:shadow',partMatrix(s.x,.06,s.z,s.a,0,0,1));
 place('body',0,breath,0,0,Math.sin(t*1.3)*laugh);place('head',0,1.72+breath+laugh,0,Math.sin(t*1.1)*.05,Math.sin(t*1.3)*laugh*2);
 const wave=s.pose==='wave'||s.pose==='cheer'?2.5+Math.sin(t*6)*.35:s.pose==='flag'?(s.go?2.9+Math.sin(t*9)*.5:1.9):s.pose==='judge'?.4+Math.sin(t*.8)*.1:.15;
 place('arm',.6,1.62+breath,0,-.1,s.pose==='cheer'?2.5+Math.sin(t*6+Math.PI)*.35:.18);// left hand rests (or cheers)
 place('arm',-.6,1.62+breath,0,0,-wave);
 if(s.pose==='flag')place('flag',-.6,1.62+breath,0,0,-wave);
}
// Reindeer at (x,y,z) heading a; gallop 0..1 drives stride, flying folds the legs.
export function reindeerParts(x,y,z,a,t,gallop,add,{rudolph=false,flying=false,phase=0}={}){
 const c=Math.cos(a),s=Math.sin(a),ph=t*(6+8*gallop)+phase,bob=Math.abs(Math.sin(ph))*.08*gallop;
 const place=(key,dx,dy,dz,pitch=0,roll=0)=>add('deer:'+key,partMatrix(x+dx*c+dz*s,y+dy,z-dx*s+dz*c,a,pitch,roll,1));
 place('body',0,bob,0,flying?-.08:0);place('head',0,1.62+bob,.68,flying?-.15:Math.sin(ph)*.08*gallop);place(rudolph?'rudolph':'nose',0,1.62+bob,.68,flying?-.15:Math.sin(ph)*.08*gallop);
 for(const [dx,dz,off] of [[-.17,.42,0],[.17,.42,.6],[-.17,-.42,Math.PI],[.17,-.42,Math.PI+.6]]){
  const swing=flying?(dz>0?-.9:.9)+Math.sin(ph+off)*.25:Math.sin(ph+off)*.75*gallop;place('leg',dx,.95+bob,dz,swing);}
}
// A sleigh team: the sleigh, two reindeer ahead (or Santa's five with Rudolph in front).
// pitch tilts the whole team (negative = nose up), used by the flight over the village.
const BIG_TEAM=[[3.4,-.45],[3.4,.45],[4.9,-.45],[4.9,.45],[6.4,0]],RACE_TEAM=[[2.15,-.42],[2.15,.42]];
export function sleighTeamParts(x,y,z,a,t,speed,add,{big=false,flying=false,phase=0,pitch=0}={}){
 const c=Math.cos(a),s=Math.sin(a),gallop=flying?.8:clamp01(speed/14),lift=Math.sin(-pitch);
 add('sleigh:'+(big?'big':'body'),partMatrix(x,y+(gallop>.05&&!flying?Math.abs(Math.sin(t*14+phase))*.03:0),z,a,pitch,0,1));
 if(!flying)add('sleigh:shadow',partMatrix(x+s*(big?2:1.1),.05,z+c*(big?2:1.1),a,0,0,big?1.6:1));
 (big?BIG_TEAM:RACE_TEAM).forEach(([dz,dx],i)=>reindeerParts(x+dx*c+dz*s,y+dz*lift,z-dx*s+dz*c,a,t,gallop,add,{rudolph:big&&i===BIG_TEAM.length-1,flying,phase:phase+i*.7}));
}
// Where the racing elf sits in the sleigh (local offset backwards from the sleigh centre).
export const SEAT_BACK=.3;
// Santa's flight over the square before a gift rain: from the south-west, low over the
// plaza at SANTA_DROP_AGE (when the presents land), then climbing away to the north-east.
export const SANTA_FLIGHT_SECONDS=14,SANTA_DROP_AGE=6,SANTA_FLIGHT_SPEED=18;
const FLIGHT_DIR=[.94,.34];
export function santaFlight(age){const k=age-SANTA_DROP_AGE,u=k/8,v=SANTA_FLIGHT_SPEED;
 return {x:FLIGHT_DIR[0]*v*k,y:16+16*u*u,z:4+FLIGHT_DIR[1]*v*k,a:Math.atan2(FLIGHT_DIR[0],FLIGHT_DIR[1]),pitch:-Math.atan(4*u/v)};}
// Santa in the flying sleigh: seated, waving.
export function flyingSantaParts(f,t,add){
 const c=Math.cos(f.a),s=Math.sin(f.a),back=-.55;
 const place=(key,dx,dy,dz,pitch=0,roll=0)=>add('santa:'+key,partMatrix(f.x+dx*c+dz*s,f.y+dy+dz*Math.sin(-f.pitch),f.z-dx*s+dz*c,f.a,pitch+f.pitch,roll,.95));
 place('body',0,.15,back);place('head',0,1.8,back,.1);place('arm',.6,1.7,back,-.3,.2);place('arm',-.6,1.7,back,0,-(2.5+Math.sin(t*6)*.35));
}
// The software and compatibility renderers have no instancing: copy posed parts into a mesh.
export function bakePart(target,geometry,m){const a=geometry.a;for(let i=0;i<a.length;i+=9){const x=a[i],y=a[i+1],z=a[i+2],nx=a[i+3],ny=a[i+4],nz=a[i+5];
 target.a.push(m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14],m[0]*nx+m[4]*ny+m[8]*nz,m[1]*nx+m[5]*ny+m[9]*nz,m[2]*nx+m[6]*ny+m[10]*nz,a[i+6],a[i+7],a[i+8]);}}
