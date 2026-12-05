// rc.18 Schneeballschlacht 2.0: power-ups on the snow (Riesenschneeball, Dreifachwurf,
// Schutzmütze) and, when teams play, the castle on the plaza (König der Burg). The numbers come
// from world-layout.json (snowfight.powerups / snowfight.castle); server.py uses the same.
import {WORLD} from './world-layout.js';
import {Mesh} from './engine.js';
import {partMatrix} from './avatar.js';
import {TEAMS,teamOf} from './teams.js';
export const POWERUPS=WORLD.snowfight.powerups,CASTLE=WORLD.snowfight.castle;
export const POWER_NAMES=Object.freeze({giant:'Riesenschneeball',triple:'Dreifachwurf',hat:'Schutzmütze'});
export const POWER_ICONS=Object.freeze({giant:'❄️',triple:'🔱',hat:'🧢'});
// The shot scale of a giant ball (the server's hit radius grows by giantRadius / .85).
export const GIANT_SCALE=2.3;
// Height of the worn Schutzmütze above the ground: over every hat (they sit at 1.9 and reach ~2.55).
export const WORN_Y=2.62;

function bobbleHat(m,s=1,stripe='#f4f0e6',base='#c8323f'){
 m.cyl(0,.05*s,0,.27*s,.27*s,.1*s,stripe,12);
 for(let i=0;i<3;i++)m.cyl(0,(.15+i*.1)*s,0,(.25-i*.06)*s,(.2-i*.06)*s,.1*s,i%2?stripe:base,12);
 m.smoothSphere(0,.47*s,0,.1*s,.1*s,.1*s,'#f8fbff',8,5);
}
export function snowfightMeshes(){
 const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 // Pick-ups: a giant snowball, three small ones, a striped bobble hat; a ring marks each on the snow.
 put('power:giant',m=>{m.smoothSphere(0,0,0,.42,.42,.42,'#f6fbff',12,7);m.smoothSphere(.18,.2,.25,.1,.1,.1,'#ffffff',6,4);});
 put('power:triple',m=>{for(let i=0;i<3;i++){const a=i*Math.PI*2/3;m.smoothSphere(Math.cos(a)*.22,0,Math.sin(a)*.22,.17,.17,.17,'#f6fbff',8,5);}m.smoothSphere(0,.22,0,.15,.15,.15,'#f6fbff',8,5);});
 put('power:hat',m=>bobbleHat(m,1.15));
 put('power:ring',m=>{for(let i=0;i<20;i++){const a=i*Math.PI/10,b=(i+.6)*Math.PI/10,r0=.62,r1=.78;m.quad([Math.cos(a)*r0,0,Math.sin(a)*r0],[Math.cos(b)*r0,0,Math.sin(b)*r0],[Math.cos(b)*r1,0,Math.sin(b)*r1],[Math.cos(a)*r1,0,Math.sin(a)*r1],'#ffd45b',[0,1,0]);}});
 // Worn: the Schutzmütze sits over the elf's own hat.
 put('power:worn',m=>bobbleHat(m,1.25,'#ffd45b','#c8323f'));
 // The castle: a ring of snow bricks on the ground and a flag pole; one flag per team, a white one.
 put('castle:ring',m=>{const R=CASTLE.radius,n=28;for(let i=0;i<n;i++){const a=i*Math.PI*2/n;m.box(Math.cos(a)*R,.16,Math.sin(a)*R,.5,.32,.32,i%2?'#eef6fb':'#d9e8f2',-a+Math.PI/2);}});
 put('castle:pole',m=>{m.cyl(0,2.1,0,.07,.06,4.2,'#8a5a35',8);m.smoothSphere(0,4.27,0,.12,.12,.12,'#ffd45b',8,5);m.cyl(0,.15,0,.45,.5,.3,'#eef6fb',10);});
 for(const [key,{color}] of [...Object.entries(TEAMS),['none',{color:'#f4f8fc'}]])put('castle:flag:'+key,m=>{
  for(let i=0;i<6;i++){const x0=i*.18,x1=x0+.18,w0=Math.sin(i*.9)*.07,w1=Math.sin((i+1)*.9)*.07;
   m.quad([x0,0,w0],[x1,0,w1],[x1,.62,w1],[x0,.62,w0],color,[0,0,1]);}});
 return parts;
}
// view: {powerups:[[id,x,z,kind]], castle:[team, seconds]|null, wearers:[{x,y,z,a,ground}]}.
export function snowfightParts(view,t,add){
 if(!view)return;
 for(const [id,x,z,kind] of view.powerups||[]){if(!POWER_NAMES[kind])continue;const bob=.75+Math.sin(t*2.6+id)*.12;
  add('power:ring',partMatrix(x,.06,z,t*.8+id,0,0,1));add('power:'+kind,partMatrix(x,bob,z,t*1.7+id,0,0,1));}
 if(view.castle){const [cx,cz]=CASTLE.pos,team=teamOf(view.castle[0])?view.castle[0]:'none';
  add('castle:ring',partMatrix(cx,0,cz,0,0,0,1));add('castle:pole',partMatrix(cx,0,cz,0,0,0,1));
  add('castle:flag:'+team,partMatrix(cx+.05,3.45,cz,Math.sin(t*1.3)*.25,0,0,1));}
 // The Schutzmütze floats above the elf's own hat (hats sit at 1.9), bobbing and turning slowly.
 for(const p of view.wearers||[])add('power:worn',partMatrix(p.x,(p.y||0)+(p.ground||0)+WORN_Y+Math.sin(t*3+p.x)*.05,p.z,t*1.2+p.x,0,0,1));
}
// The HUD line about the own power-up, or '' without one.
export function powerLine(kind,left){
 if(!POWER_NAMES[kind]||!(left>0))return '';
 if(kind==='hat')return `🧢 Schutzmütze fängt noch ${left===1?'einen Treffer':left+' Treffer'}`;
 return `${POWER_ICONS[kind]} ${POWER_NAMES[kind]} ×${left} · F werfen`;
}
// A short line about the castle for the hint: who holds it, and where it is.
export function castleLine(castle,own){
 if(!castle)return '';const [team,held]=castle,holder=teamOf(team),[cx,cz]=CASTLE.pos,inside=own&&Math.hypot(own.x-cx,own.z-cz)<=CASTLE.radius;
 if(!holder)return inside?'🏰 Halte die Burg mit deinem Team!':'🏰 Die Burg ist frei – erobert sie im Team!';
 return `🏰 ${holder.badge} ${holder.name} halten die Burg · ${Math.floor(held)} s`+(inside&&team===own?.team?' · +'+CASTLE.points+' pro Sekunde':'');
}
