// Original modular low-poly character. Geometry is created once; parts are
// animated with rigid pivot transforms and batched as Babylon thin instances.
import {Mesh} from './engine.js';
export const COLORS=['#d44e47','#3da66d','#4d91db','#ad76de','#f0af41','#ea78a7','#34bfc0','#e8e2d4','#874c37','#475376','#b6d84e','#f17d49','#8b3159','#1e746e','#b9acdb','#e9c38b'];
export const HATS=['elf','santa','reindeer','snowman','crown','gingerbread','penguin','tree'];
export const SKINS=['#f5c6a1','#d69e73','#a86c49','#75462f','#e9b38b','#935b43'];
export const OUTFITS=['classic','scarf','baker','reindeer','snowman','royal'];
export const EMOTES=['wave','dance','cheer','bow','clap','laugh','dab','flex','shiver','facepalm','heart','twirl'];
export const EMOTE_SECONDS=3;
const pick=(v,arr)=>arr.includes(v)?v:arr[0];
export function appearance(p={}){return {color:pick(p.color,COLORS),hat:pick(p.hat,HATS),skin:pick(p.skin,SKINS)};}
const white='#fff2dc',dark='#343747',gold='#ffd46a',pants='#4c5064';
function mesh(fn){const g=new Mesh();fn(g);return g;}
// rc.17 faces. Strokes are thin quads just in front of the head ellipsoid (rx .415, ry .405,
// rz .37), so the same face fits every skin tone and hair colour.
export const FACES=Object.freeze(['neutral','blink','happy','surprised','dizzy','focused','cold','sad','wink','yawn']);
const EYE='#27354a',MOUTH='#713c38',BROW='#5a3a28',BLUSH='#d78479';
const surface=(x,y)=>.37*Math.sqrt(Math.max(0,1-(x/.415)**2-(y/.405)**2));
function stroke(g,x1,y1,x2,y2,w,c){const dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy)||1,nx=-dy/l*w/2,ny=dx/l*w/2,z=(x,y)=>surface(x,y)+.018;
 g.quad([x1-nx,y1-ny,z(x1,y1)],[x2-nx,y2-ny,z(x2,y2)],[x2+nx,y2+ny,z(x2,y2)],[x1+nx,y1+ny,z(x1,y1)],c,[0,0,1]);}
function curve(g,pts,w,c){for(let i=0;i<pts.length-1;i++)stroke(g,...pts[i],...pts[i+1],w,c);}
function face(g,kind){
 const eye=(q,rx=.059,ry=.079,dy=0)=>{g.smoothSphere(q*.15,.045+dy,.335,rx,ry,.047,EYE,8,4);g.smoothSphere(q*.15+.015,.068+dy+(ry-.079)*.6,.37,.017,.021,.015,white,5,3);};
 const shut=q=>curve(g,[[q*.15-.055,.05],[q*.15,.035],[q*.15+.055,.05]],.022,EYE);
 const arch=q=>curve(g,[[q*.15-.058,.03],[q*.15,.08],[q*.15+.058,.03]],.024,EYE);
 const cheeks=(c=BLUSH,s=1)=>{for(const q of [-1,1])g.smoothSphere(q*.23,-.10,.305,.075*s,.049*s,.045,c,6,3);};
 const brows=(inner,outer)=>{for(const q of [-1,1])stroke(g,q*.085,inner,q*.215,outer,.026,BROW);};
 const flat=(w=.12)=>g.box(0,-.16,.348,w,.028,.045,MOUTH),oh=(rx=.045,ry=.055)=>g.smoothSphere(0,-.17,.345,rx,ry,.035,MOUTH,8,4);
 if(kind==='neutral'){for(const q of [-1,1])eye(q);cheeks();flat();}
 else if(kind==='blink'){for(const q of [-1,1])shut(q);cheeks();flat();}
 else if(kind==='happy'){for(const q of [-1,1])arch(q);cheeks('#e07f80',1.2);curve(g,[[-.09,-.125],[-.05,-.165],[0,-.175],[.05,-.165],[.09,-.125]],.03,MOUTH);}
 else if(kind==='surprised'){for(const q of [-1,1])eye(q,.07,.095,.008);brows(.2,.19);cheeks();oh();}
 else if(kind==='dizzy'){for(const q of [-1,1]){stroke(g,q*.15-.05,.0,q*.15+.05,.09,.026,EYE);stroke(g,q*.15-.05,.09,q*.15+.05,.0,.026,EYE);}cheeks();curve(g,[[-.08,-.16],[-.04,-.14],[0,-.165],[.04,-.14],[.08,-.16]],.026,MOUTH);}
 else if(kind==='focused'){for(const q of [-1,1])eye(q,.059,.05,-.008);brows(.12,.16);cheeks();flat(.15);}
 else if(kind==='cold'){for(const q of [-1,1])eye(q,.059,.06);cheeks('#9fc3e0');g.box(0,-.16,.35,.13,.05,.04,'#f8f4ec');g.box(0,-.16,.372,.135,.008,.01,MOUTH);}
 else if(kind==='sad'){for(const q of [-1,1])eye(q,.055,.07);brows(.18,.14);cheeks();curve(g,[[-.075,-.185],[-.035,-.158],[.035,-.158],[.075,-.185]],.026,MOUTH);}
 else if(kind==='wink'){eye(-1);arch(1);cheeks('#e07f80',1.1);curve(g,[[-.08,-.155],[.02,-.168],[.085,-.13]],.028,MOUTH);}
 else if(kind==='yawn'){for(const q of [-1,1])shut(q);cheeks();oh(.06,.075);}
}
const HAPPY_EMOTES=new Set(['wave','dance','cheer','bow','clap','laugh','heart','twirl']);
const SEEDS=new Map();
// A stable 0..1 number per elf, so blinking and idling are not in sync across the plaza.
export function seedOf(p){const k=String(p.id??p.name??p.color??'');let h=SEEDS.get(k);if(h===undefined){h=7;for(const c of k)h=(h*31+c.charCodeAt(0))>>>0;h=(h%997)/997;if(SEEDS.size<4096)SEEDS.set(k,h);}return h;}
const noise=x=>{const s=Math.sin(x*12.9898)*43758.5453;return s-Math.floor(s);};
// The face for this frame: knocked down, emotes, sled speed, a fresh score, a high jump,
// effort, the idle action, else neutral with a short blink every few seconds.
export function expression(p,t){
 if(p.knock>0)return 'dizzy';
 const e=EMOTES.includes(p.emote)?p.emote:'';
 if(e)return HAPPY_EMOTES.has(e)?'happy':e==='shiver'?'cold':e==='facepalm'?'sad':'wink';
 if(p.sledding||p.sleigh){const v=p.speed||0;if(v>13)return 'surprised';if(v>4)return 'happy';}
 if((p.joyUntil||0)>t)return 'happy';
 if((p.y||0)>.9)return 'surprised';
 if(p.punch>0||p.running&&p.moving)return 'focused';
 const idle=idleAction(p,p.animation?.idle||0);if(idle[1]>.3&&(idle[0]==='rub'||idle[0]==='yawn'))return idle[0]==='rub'?'cold':'yawn';
 return (t+seedOf(p)*7)%4.3<.14?'blink':'neutral';
}
// Idle actions after three seconds of standing still: one per seven-second slot, 2.6 s long.
export const IDLE_ACTS=Object.freeze(['look','stretch','rub','tap','scratch','yawn']);
export function idleAction(p,idle){
 if(!(idle>=3))return ['',0];
 const slot=Math.floor((idle-3)/7),at=idle-3-slot*7;if(at>2.6)return ['',0];
 let kind=IDLE_ACTS[Math.floor(noise(seedOf(p)*13.7+slot*.731)*IDLE_ACTS.length)];
 // With full hands only the head looks around (the arms stay on the item).
 if(p.item||p.toy)kind='look';
 return [kind,Math.max(0,Math.min(1,at/.35,(2.6-at)/.35))];
}
// Knockdown in three beats: tumble backwards, lie there, push up and stand. `knockTotal` is
// the first remaining time the client saw (game.js); without it a punch (1.05 s) is assumed.
// The beats join without a jump: the body lands flat and bounces back up a little from there.
export function knockPose(p){
 if(!(p.knock>0))return {fall:0,lift:0,flail:0,kneel:0,push:0};
 const T=p.knockTotal>=p.knock?p.knockTotal:Math.max(p.knock,1.05),e=T-p.knock,tumble=Math.min(.3,T*.3),rise=Math.min(.55,T*.45);
 if(e<tumble){const k=e/tumble;return {fall:-1.5*(1-(1-k)**3),lift:Math.sin(Math.PI*k)*.22,flail:1,kneel:0,push:0};}
 if(p.knock>rise){const k=e-tumble;return {fall:-1.5+.12*Math.exp(-k*9)*Math.sin(k*28),lift:0,flail:Math.max(0,1-k*3),kneel:0,push:0};}
 const k=1-p.knock/rise,s=k*k*(3-2*k);return {fall:-1.5*(1-s),lift:0,flail:0,kneel:Math.sin(Math.PI*k),push:Math.sin(Math.PI*Math.min(1,k*1.6))};
}
export function avatarMeshes(){
 const result=new Map();const put=(key,fn)=>result.set('elf:'+key,mesh(fn));
 put('shadow',g=>g.disk(0,0,0,.57,.45,'#9bb8c9',14));
 // rc.10: rounded trousers, a fluffy cuff and a curled elf boot instead of stacked boxes.
 put('leg',g=>{g.smoothSphere(0,-.15,0,.155,.22,.16,pants,10,6);g.smoothSphere(0,-.31,0,.185,.075,.185,white,10,4);g.smoothSphere(0,-.45,.07,.175,.125,.27,dark,10,6);g.smoothSphere(0,-.40,.30,.075,.075,.075,dark,8,4);g.smoothSphere(0,-.36,.355,.05,.05,.05,gold,6,4);g.smoothSphere(0,-.545,.08,.17,.03,.28,'#1f2230',12,4);});
 for(const c of COLORS){
  // rc.10: a round coat with soft fur trims (hem and collar) and a buckled belt, no box edges.
  put('coat:'+c,g=>{g.smoothSphere(0,.27,0,.51,.52,.37,c,16,8);g.smoothSphere(0,.05,0,.47,.07,.355,dark,16,4);g.smoothSphere(0,.06,.35,.12,.1,.04,gold,8,4);g.smoothSphere(0,.06,.385,.06,.05,.012,dark,6,3);g.smoothSphere(0,.55,0,.37,.1,.31,white,14,5);g.smoothSphere(0,-.08,0,.53,.105,.41,white,16,5);for(let i=0;i<2;i++)g.smoothSphere(0,.23+i*.15,.355,.05,.05,.045,gold,8,4);});
  put('arm:'+c,g=>{g.smoothSphere(0,-.15,0,.17,.24,.17,c,10,6);g.smoothSphere(0,-.33,0,.165,.065,.165,white,10,4);g.smoothSphere(0,-.43,.015,.15,.145,.14,dark,8,4);g.smoothSphere(.10,-.40,.05,.07,.08,.08,dark,6,3);});
 }
 // rc.10: hair covers the back of the head, so elves seen from behind are no bald skin-coloured ball.
 const hair=['#7a4a2a','#3b2a20','#2a1d17','#1d1512','#c98b4a','#4a2e22'];
 // rc.17: the face (eyes, brows, cheeks, mouth) is its own part with ten expressions, see FACES.
 for(const [i,s] of SKINS.entries()){put('head:'+s,g=>{g.smoothSphere(0,0,0,.415,.405,.37,s,12,7);g.smoothSphere(0,.035,-.075,.43,.385,.335,hair[i],12,7);for(const q of [-1,1])g.smoothSphere(q*.15,.155,.33,.075,.022,.03,hair[i],6,3);for(const q of [-1,1])g.smoothSphere(q*.40,-.01,0,.13,.16,.12,s,8,4);g.smoothSphere(0,-.035,.365,.084,.067,.083,s,8,4);});}
 for(const kind of FACES)put('face:'+kind,g=>face(g,kind));
 // Hat colors are deliberately fixed; the chosen coat color remains visible.
 put('hat:elf',g=>{g.cyl(0,.01,0,.46,.46,.13,'#f3d16f',12);g.cyl(0,.30,0,.43,.025,.59,'#287d59',12);g.smoothSphere(0,.61,0,.105,.105,.105,gold,8,4);});
 put('hat:santa',g=>{g.cyl(0,.01,0,.47,.47,.15,white,12);g.cyl(0,.27,0,.43,.12,.48,'#c74345',12);g.smoothSphere(.04,.51,0,.15,.12,.15,'#c74345',8,4);g.smoothSphere(.14,.55,.01,.14,.14,.14,white,8,5);});
 put('hat:reindeer',g=>{g.smoothSphere(0,.05,-.02,.45,.19,.38,'#a46b43',10,5);for(const q of [-1,1]){g.smoothSphere(q*.35,.22,0,.16,.12,.16,'#9f653d',8,4);g.box(q*.27,.33,-.03,.095,.47,.12,'#74513c');g.box(q*.37,.43,-.03,.24,.10,.12,'#74513c');g.box(q*.45,.52,-.03,.09,.25,.12,'#74513c');g.box(q*.18,.49,-.03,.09,.19,.12,'#74513c');}g.smoothSphere(0,-.34,.40,.10,.1,.11,'#e94d4c',8,4);});
 put('hat:snowman',g=>{g.cyl(0,.02,0,.54,.54,.10,'#303d52',14);g.cyl(0,.24,0,.34,.32,.42,'#303d52',12);g.cyl(0,.085,0,.35,.35,.10,'#d34f50',12);g.smoothSphere(.28,.11,.22,.07,.07,.07,gold,6,4);});
 put('hat:crown',g=>{g.cyl(0,.05,0,.43,.43,.15,'#e3ac37',12);for(let i=0;i<6;i++){const a=i*Math.PI/3;g.cyl(Math.sin(a)*.33,.23,Math.cos(a)*.33,.12,.02,.4,'#ffd56a',5);g.smoothSphere(Math.sin(a)*.33,.46,Math.cos(a)*.33,.07,.07,.07,'#e2575a',6,3);}});
 put('hat:gingerbread',g=>{g.smoothSphere(0,.05,0,.48,.18,.43,'#9b5832',12,6);g.smoothSphere(0,.30,0,.33,.32,.28,'#b57644',10,6);for(const q of [-1,1])g.smoothSphere(q*.12,.34,.25,.07,.07,.04,white,6,3);g.box(0,.18,.27,.15,.035,.035,white);});
 put('hat:penguin',g=>{g.smoothSphere(0,.11,0,.48,.27,.42,'#263744',12,6);g.smoothSphere(0,.08,.28,.30,.23,.17,white,10,5);for(const q of [-1,1])g.smoothSphere(q*.12,.17,.42,.045,.045,.04,dark,6,3);g.smoothSphere(0,.03,.43,.11,.07,.10,'#ed9a38',6,4);});
 put('hat:tree',g=>{for(let i=0;i<3;i++)g.cyl(0,.10+i*.18,0,.47-i*.12,.05,.38,'#3a9060',9);g.smoothSphere(0,.63,0,.12,.12,.12,gold,7,4);for(let i=0;i<5;i++){const a=i*2.4;g.smoothSphere(Math.sin(a)*.30,.12+i*.07,Math.cos(a)*.30,.075,.075,.075,i%2?gold:'#d44550',6,3);}});
 put('outfit:scarf',g=>{g.cyl(0,.60,0,.40,.40,.19,'#cf4352',12);g.box(.23,.36,.33,.23,.47,.12,'#cf4352');for(let i=0;i<3;i++)g.box(.23,.17+i*.12,.40,.24,.05,.04,'#fff0c9');});
 put('outfit:baker',g=>{g.smoothSphere(0,.2,.33,.33,.4,.06,'#f9e3c2',12,6);g.smoothSphere(0,.04,.39,.19,.12,.03,'#b67d50',10,4);g.box(0,.39,.39,.48,.06,.04,'#d66e64');g.box(-.20,.50,.29,.07,.30,.10,'#fff7dd');g.box(.20,.50,.29,.07,.30,.10,'#fff7dd');});
 put('outfit:reindeer',g=>{g.smoothSphere(0,.27,.25,.40,.46,.16,'#a16c46',12,6);g.smoothSphere(0,.27,.38,.27,.37,.075,'#e7c39a',10,5);g.cyl(0,.56,0,.38,.38,.13,'#935640',10);g.smoothSphere(0,.46,.37,.09,.09,.08,gold,8,4);});
 put('outfit:snowman',g=>{g.smoothSphere(0,.26,.12,.48,.47,.32,'#f0f8ff',12,6);for(let i=0;i<3;i++)g.smoothSphere(0,.08+i*.18,.43,.060,.060,.04,'#343747',7,4);g.cyl(0,.60,0,.40,.40,.16,'#559ed2',10);});
 put('outfit:royal',g=>{g.smoothSphere(0,.2,-.3,.47,.5,.085,'#783e76',14,6);g.smoothSphere(0,-.16,-.3,.44,.05,.1,gold,12,4);g.cyl(0,.58,0,.42,.42,.17,'#a44b88',12);for(const q of [-1,1])g.smoothSphere(q*.39,.51,0,.19,.09,.22,gold,8,4);g.smoothSphere(0,.49,.33,.10,.10,.07,'#f7d15e',7,4);});
 return result;
}
// Compose yaw about world Y, then local Z roll, then local X pitch. Column-major.
export function partMatrix(x,y,z,yaw=0,pitch=0,roll=0,scale=1){
 const c=Math.cos(yaw),s=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch),r=Math.cos(roll),q=Math.sin(roll);
 return [c*r*scale,q*scale,-s*r*scale,0,(-c*q*a+s*b)*scale,r*a*scale,(s*q*a+c*b)*scale,0,(c*q*b+s*a)*scale,-r*b*scale,(-s*q*b+c*a)*scale,0,x,y,z,1];
}
// A smooth phase integrates time, never world coordinates; avoids foot jitter.
export function advanceAnimation(p,t){
 const state=p.animation||(p.animation={t,phase:0,weight:0});
 const dt=Math.max(0,Math.min(.1,t-state.t));state.t=t;
 const active=p.moving&&!p.emote&&!p.seat&&!p.knock&&p.y<.13;const goal=active?1:0;
 state.weight+=(goal-state.weight)*(1-Math.exp(-dt*12));
 // rc.17: seconds of standing still, for breathing, glancing around and the idle actions.
 const still=!p.moving&&!p.emote&&!p.seat&&!(p.knock>0)&&!p.sledding&&!p.sleigh&&!(p.punch>0)&&(p.y||0)<.13;state.idle=still?(state.idle||0)+dt:0;
 state.phase=(state.phase+dt*(p.running?15:10))%(Math.PI*2);
 return state;
}
export function avatarParts(p,t,add){
 const {color,skin,hat}=appearance(p),anim=advanceAnimation(p,t);
 const emote=EMOTES.includes(p.emote)?p.emote:'',age=Math.max(0,Math.min(EMOTE_SECONDS,p.emoteAge||0));
 const blend=emote?Math.max(0,Math.min(1,age*8,(EMOTE_SECONDS-age)*8)):0;
 const a=(p.a||0)+(emote==='twirl'?Math.PI*2*age/EMOTE_SECONDS:0),c=Math.cos(a),s=Math.sin(a);
 const walk=Math.sin(anim.phase)*anim.weight*(p.running?.95:.63),air=Math.min(1,Math.max(0,p.y*3));
 const lean=anim.weight*(p.running?.21:.09),recoil=Math.max(0,Math.min(1,p.shotPose||0));
 const bob=(1-Math.cos(anim.phase*2))*.045*anim.weight+Math.sin(t*2.7)*.025;
 const dance=emote==='dance'?Math.sin(age*10)*blend:0;
 const cheer=emote==='cheer'?blend:0;
 const bow=emote==='bow'?Math.sin(age*Math.PI/EMOTE_SECONDS)*blend:0;
 const wave=emote==='wave'?blend:0;
 // rc.17: standing still breathes, shifts its weight and glances around; after three seconds an
 // idle action (look, stretch, rub hands, tap, scratch, yawn). Knockdowns tumble, lie and rise.
 const seed=seedOf(p),kp=knockPose(p),calm=p.seat||kp.fall||emote?0:(1-anim.weight)*Math.min(1,(anim.idle||0)/1.2);
 const [act,aw]=p.seat||emote||p.knock>0?['',0]:idleAction(p,anim.idle||0),hands=!(p.item||p.toy);
 const sway=Math.sin(t*.8+seed*6)*.045*calm;
 const h=p.seat?-.01:bob+Math.abs(dance)*.07+(emote==='laugh'?Math.abs(Math.sin(age*12))*.07*blend:0)+(emote==='shiver'?Math.sin(age*25)*.025*blend:0)+kp.lift-.28*kp.kneel;
 // Knockdown and sled slope tilt the whole body about a pivot near the ground; no physics ragdoll.
 const fall=kp.fall+(p.tilt||0);
 const cf=Math.cos(fall),sf=Math.sin(fall),g=p.ground||0;
 const strike=p.punch>0?Math.sin(Math.PI*Math.min(1,p.punch/.38)):0;
 const place=(key,dx,dy,dz,pitch=0,roll=0,scale=1,yaw=0)=>{const fy=.28+(dy-.28)*cf-dz*sf,fz=(dy-.28)*sf+dz*cf;add('elf:'+key,partMatrix(p.x+dx*c+fz*s,p.y+g+fy,p.z-dx*s+fz*c,a+yaw,pitch+fall,roll,scale));};
 add('elf:shadow',partMatrix(p.x,g+.075,p.z,a,0,0,1-air*.26));
 for(const side of [-1,1]){const lift=Math.max(0,side*Math.cos(anim.phase))*anim.weight*(p.running?.13:.07)+Math.max(0,side*sway)*.5;
  let pitch=p.seat?-1.40:side*walk-air*.42-kp.kneel*.9+kp.flail*.45*Math.sin(t*18+side*1.7);if(act==='tap'&&side===1)pitch-=aw*Math.max(0,Math.sin(t*12))*.3;
  place('leg',side*.20,p.seat?.80:.57+h*.35+lift,p.seat?.12:0,pitch,side*.025+dance*.15);}
 const roll=dance*.10+Math.sin(anim.phase)*anim.weight*.045+sway;
 place('coat:'+color,0,(p.seat?.80:.62)+h,0,lean+bow*.4-recoil*.08,roll);
 if(OUTFITS.includes(p.outfit)&&p.outfit!=='classic')place('outfit:'+p.outfit,0,(p.seat?.80:.62)+h,0,lean+bow*.4-recoil*.08,roll);
 const look=(Math.sin(t*.37+seed*5)*.3+Math.sin(t*1.3+seed*9)*.06)*calm+(act==='look'?aw*Math.sin(t*1.1+seed)*.75:0);
 const nod=(act==='stretch'?-.3:act==='yawn'?-.22:act==='look'?-.08:0)*aw,tiltHead=(act==='scratch'?.14:0)*aw-sway*.6;
 const headPitch=bow*.23-lean*.35-recoil*.10+nod,headRoll=dance*.13-Math.sin(anim.phase)*anim.weight*.035+tiltHead;
 place('head:'+skin,0,1.52+h,-bow*.12+lean*.19,headPitch,headRoll,1,look);
 place('face:'+expression(p,t),0,1.52+h,-bow*.12+lean*.19,headPitch,headRoll,1,look);
 place('hat:'+hat,0,1.9+h,-bow*.15+lean*.19,headPitch,headRoll,1,look);
 for(const side of [-1,1]){
  let pitch=-side*walk*.78-air*.2,roll=side*.16;
  if(p.seat)pitch=-.7;
  if(p.toy){pitch=side===1?-1.32:-.98;roll=side*.09;}else if(p.item&&side===1)pitch=-1.05;
  if(recoil){pitch-=recoil*(side===1?1.12:.35);roll+=side*recoil*.18;}
  if(strike){pitch=side===1?pitch*(1-strike)-1.57*strike:pitch-strike*.7;roll-=side*strike*.12;}
  if(emote==='clap'){pitch-=blend*1.65;roll-=side*blend*(.5+.25*Math.sin(age*15));}
  if(emote==='laugh'){pitch-=blend*.95;roll-=side*blend*.22;}
  if(emote==='dab'){pitch-=blend*(side===1?.7:1.8);roll+=side*blend*(side===1?2.3:.85);}
  if(emote==='flex'){pitch-=blend*.55;roll+=side*blend*1.9;}
  if(emote==='shiver'){pitch-=blend*.9;roll-=side*blend*(.2+.08*Math.sin(age*28));}
  if(emote==='facepalm'&&side===1){pitch-=blend*2.55;roll-=blend*.45;}
  if(emote==='heart'){pitch-=blend*2.7;roll+=side*blend*.65;}
  if(emote==='twirl'){roll+=side*blend*1.1;}
  
  if(cheer){roll+=side*2.45*cheer;pitch-=cheer*.35;}
  if(wave&&side===1){roll+=wave*(2.15+.28*Math.sin(age*13));pitch-=wave*.30;}
  if(dance){roll+=side*(.8+.65*dance)*blend;pitch+=side*dance*.55;}
  if(aw&&hands){
   if(act==='stretch'){pitch-=aw*.35;roll+=side*aw*2.6;}
   else if(act==='rub'){pitch-=aw*1.15;roll-=side*aw*(.42+.1*Math.sin(t*16));}
   else if(act==='tap'){roll+=side*aw*.55;pitch+=aw*.15;}
   else if(act==='scratch'&&side===1){pitch-=aw*2.7;roll-=aw*.3;}
   else if(act==='look'&&side===1){pitch-=aw*2.3;roll-=aw*.35;}
   else if(act==='yawn'){roll+=side*aw*1.5;pitch-=aw*.25;}}
  if(kp.flail){roll+=side*kp.flail*(1.4+.5*Math.sin(t*22+side));pitch-=kp.flail*.5;}
  if(kp.push)pitch+=kp.push*.9;
  place('arm:'+color,side*.44,(p.seat?1.22:1.14)+h,side===1?.27*strike:0,pitch,roll);
 }
}
let fallbackMeshes;
export function drawAvatarFallback(target,p,t){
 fallbackMeshes ||= avatarMeshes();
 avatarParts(p,t,(key,m)=>{const a=fallbackMeshes.get(key).a;for(let i=0;i<a.length;i+=9){const x=a[i],y=a[i+1],z=a[i+2],nx=a[i+3],ny=a[i+4],nz=a[i+5];target.a.push(m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14],m[0]*nx+m[4]*ny+m[8]*nz,m[1]*nx+m[5]*ny+m[9]*nz,m[2]*nx+m[6]*ny+m[10]*nz,a[i+6],a[i+7],a[i+8]);}});
}
