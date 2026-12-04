// rc.15 Eisbahn, Schatzkarte & Hürdenlauf: snow bollards, comets and star chains on the ice,
// treasure chests with clues and a shrinking search circle, hurdles and lap times in the run.
// Everything here only explains or draws; server.py decides with the same numbers from
// world-layout.json (scripts/make_world.py) and the same formulas (marked "mirrored").
import {Mesh,treeStar} from './engine.js';
import {WORLD} from './world-layout.js';
import {bakePart} from './santa.js';
import {partMatrix} from './avatar.js';

export const ICERINK=WORLD.icerink,TREASURE=WORLD.treasure,HURDLES=WORLD.hurdles;
const RACE=WORLD.race,TAU=Math.PI*2;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),dist=(x,z,a,b)=>Math.hypot(x-a,z-b);
const de=v=>(Math.round(v*10)/10).toFixed(1).replace('.',',');
function nearest(list,x,z){let best=null,bd=Infinity;for(const q of list||[]){const d=dist(x,z,q[1],q[2]);if(d<bd){bd=d;best=q;}}return best?[best,bd]:null;}

// ---------------------------------------------------------------- rules (mirrored in server.py)
export function onIce(x,z,y=0){const [cx,cz]=ICERINK.center;return (x-cx)**2+(z-cz)**2<ICERINK.radius**2&&y<.15;}
export const chainPoints=(base,chain)=>base+ICERINK.chainStep*(clamp(chain,1,ICERINK.chainMax)-1);
// Push a body out of the snow bollards and reflect its velocity: [x, z, vx, vz, impact speed].
export function bumperBounce(x,z,vx,vz,radius=.45,bounce=ICERINK.bounce){let hit=0;
 for(const [bx,bz,br] of ICERINK.bumpers){let dx=x-bx,dz=z-bz,d=Math.hypot(dx,dz);const lim=br+radius;if(d>=lim)continue;if(d<1e-6){dx=0;dz=1;d=1;}
  const nx=dx/d,nz=dz/d,vn=vx*nx+vz*nz;x=bx+nx*lim;z=bz+nz*lim;if(vn<0){vx-=(1+bounce)*vn*nx;vz-=(1+bounce)*vn*nz;hit=Math.max(hit,-vn);}}
 return [x,z,vx,vz,hit];}
// A comet glides straight on and bounces off the rink edge and the bollards without losing speed.
export function cometStep(x,z,vx,vz,dt){const [cx,cz]=ICERINK.center,lim=ICERINK.radius-1;x+=vx*dt;z+=vz*dt;const dx=x-cx,dz=z-cz,d=Math.hypot(dx,dz);
 if(d>lim){const nx=dx/d,nz=dz/d,vn=vx*nx+vz*nz;x=cx+nx*lim;z=cz+nz*lim;if(vn>0){vx-=2*vn*nx;vz-=2*vn*nz;}}
 const [bx,bz,bvx,bvz]=bumperBounce(x,z,vx,vz,.5,1);return [bx,bz,bvx,bvz];}
export const zoneRadius=age=>{const [a,b]=TREASURE.zone;return a+(b-a)*clamp(age/TREASURE.reveal,0,1);};
// Crossing the hurdle line in running direction, inside its width.
export function hurdleCross(h,ox,oz,x,z){const [hx,hz,yaw]=h,ux=Math.sin(yaw),uz=Math.cos(yaw),a=(ox-hx)*ux+(oz-hz)*uz,b=(x-hx)*ux+(z-hz)*uz;
 if(!(a<0&&0<=b))return false;const f=a/(a-b),px=ox+(x-ox)*f-hx,pz=oz+(z-oz)*f-hz;return Math.abs(px*uz-pz*ux)<=HURDLES.width/2;}
// The leg towards the next checkpoint (checkpoint = checkpoints passed so far).
export const legOf=checkpoint=>((checkpoint-1)%RACE.length+RACE.length)%RACE.length;

// ---------------------------------------------------------------- between snapshots
// Comets glide on in server-sized steps; chests, fallen hurdles and chains age with the clock.
export function cometsNow(comets,late){const out=[];
 for(const c of comets||[]){let [id,x,z,vx,vz]=c,left=clamp(late,0,.5);while(left>1e-6){const h=Math.min(.05,left);[x,z,vx,vz]=cometStep(x,z,vx,vz,h);left-=h;}out.push([id,x,z,vx,vz]);}
 return out;}
export const chestsNow=(chests,late)=>(chests||[]).map(c=>{const q=c.slice();q[5]=c[5]+late;return q;});
export const hurdlesNow=(down,late)=>(down||[]).map(([i,age])=>[i,age+late]).filter(([,age])=>age<HURDLES.reset);

// ---------------------------------------------------------------- texts and hints
export function icePanel(chain){const c=ICERINK;
 const lines=[`⭐ Sterne +${c.star} · ☄️ Kometen +${c.cometPoints} · jeder weitere Fang binnen ${c.chain} s: +${c.chainStep} pro Glied (bis +${c.chainStep*(c.chainMax-1)})`];
 if(chain&&chain[0]>0&&chain[1]>0)lines.push(`⛸️ Kette ×${chain[0]} · nächster Fang +${c.chainStep*Math.min(chain[0],c.chainMax-1)} extra · noch ${de(chain[1])} s`);
 else lines.push('⛸️ Fang schnell hintereinander für eine Kette · an den Schneepollern prallst du ab');
 return lines.join('\n');}
export function iceHint(ctx,goXZ){const {x,z,stars=[],comets=[],chain}=ctx,c=ICERINK,next=chain&&chain[0]>0&&chain[1]>0?Math.min(chain[0]+1,c.chainMax):1;
 const comet=nearest(comets,x,z),star=nearest(stars,x,z),[cx,cz]=c.center;
 if(comet&&comet[1]<c.cometReach-.05)return `[ E ] Komet fangen · +${chainPoints(c.cometPoints,next)}`;
 if(star&&star[1]<2.2-.05)return `[ E ] Stern sammeln · +${chainPoints(c.star,next)}`;
 if(dist(x,z,cx,cz)>c.radius+1)return goXZ(cx,cz,'⛸️ Eis-Arena');
 if(comet&&comet[1]<12)return goXZ(comet[0][1],comet[0][2],`☄️ Komet +${c.cometPoints}`);
 if(star)return goXZ(star[0][1],star[0][2],`⭐ Stern +${c.star}`);
 return '⛸️ Auf dem Eis gleitest du weiter · früh bremsen';}
export const chestClue=spot=>TREASURE.spots[spot]?.[2]||'';
export const heat=d=>d<5?'🔥 heiß!':d<10?'♨️ warm':d<18?'🌤️ lauwarm':'❄️ kalt';
export function huntPanel(chests){const n=(chests||[]).length,lines=[`🗝️ ${n} ${n===1?'Schatztruhe':'Schatztruhen'} · je +${TREASURE.points} · Kreis auf der Karte wird kleiner, nach ${TREASURE.reveal} s zeigt ein Lichtstrahl die Truhe`];
 for(const [i,c] of (chests||[]).slice(0,3).entries())lines.push(`${i+1}. ${chestClue(c[6])} · `+(c[5]>=TREASURE.reveal?'✨ Lichtstrahl':`Kreis ${Math.round(zoneRadius(c[5]))} m`));
 lines.push(`⭐ Goldene Sterne +${TREASURE.star} findest du auch auf der Karte.`);
 return lines.join('\n');}
export function huntHint(ctx,goXZ){const {x,z,chests=[],stars=[]}=ctx,chest=nearest(chests,x,z),star=nearest(stars,x,z);
 if(chest&&chest[1]<TREASURE.reach-.05)return `[ E ] Schatztruhe öffnen · +${TREASURE.points}`;
 if(star&&star[1]<2.2-.05)return `[ E ] Stern sammeln · +${TREASURE.star}`;
 // The chest to look for: a revealed one counts by its own distance, the others by the way to their circle.
 let zone=null,gap=Infinity;for(const c of chests){const d=c[5]>=TREASURE.reveal?dist(x,z,c[1],c[2]):Math.max(0,dist(x,z,c[3],c[4])-zoneRadius(c[5]));if(d<gap){gap=d;zone=c;}}
 if(!zone)return star?goXZ(star[0][1],star[0][2],`⭐ Stern +${TREASURE.star}`):'Suche goldene Sterne';
 if(zone[5]>=TREASURE.reveal)return goXZ(zone[1],zone[2],`✨ Schatztruhe im Lichtstrahl · +${TREASURE.points}`);
 if(gap>0)return goXZ(zone[3],zone[4],'🗝️ '+chestClue(zone[6]));
 return `🗝️ ${chestClue(zone[6])} · ${heat(dist(x,z,zone[1],zone[2]))}`+(star?` · Stern ${Math.round(star[1])} m`:'');}
export function racePanel(prog,record){const [cp=0,lap=-1,best=0]=prog||[],n=RACE.length;
 const time=[lap>=0?`⏱️ Diese Runde: ${de(lap)} s`:'⏱️ Die Zeit läuft ab deiner ersten vollen Runde'];
 if(best>0)time.push(`Bestzeit ${de(best)} s`);if(record)time.push(`Rekord: ${record[0]} ${de(record[1])} s`);
 return [`Checkpoint ${cp%n+1} / ${n} · Runden: ${Math.floor(cp/n)}`,time.join(' · '),`🚧 ${HURDLES.list.length} Hürden: mit der Leertaste sauber drüber +${HURDLES.points} · zu tief = stolpern`].join('\n');}
// The nearest hurdle ahead on the current leg: [index, metres] or null.
export function hurdleAhead(x,z,checkpoint,range=8){const leg=legOf(checkpoint);let best=null;
 for(const [i,h] of HURDLES.list.entries()){if(h[3]!==leg)continue;const ux=Math.sin(h[2]),uz=Math.cos(h[2]),a=(h[0]-x)*ux+(h[1]-z)*uz,side=Math.abs((x-h[0])*uz-(z-h[1])*ux);
  if(a>0&&a<=range&&side<=HURDLES.width/2+.5&&(!best||a<best[1]))best=[i,a];}
 return best;}
export function raceHint(ctx,goXZ){const {x,z,checkpoint=0,down=[]}=ctx,[cx,cz]=RACE[checkpoint%RACE.length],h=hurdleAhead(x,z,checkpoint);
 if(h)return down.some(d=>d[0]===h[0])?'🚧 Die Hürde liegt um · einfach weiterlaufen':`🚧 Hürde in ${Math.max(1,Math.round(h[1]))} m · [ Leertaste ] springen · sauber +${HURDLES.points}`;
 return dist(x,z,cx,cz)<3.2?'Checkpoint durchlaufen!':goXZ(cx,cz,'Checkpoint');}

// ---------------------------------------------------------------- models
// A packed-snow bollard with red bands and an ice crystal on top (radius .75, feet at 0).
function bollard(m){m.cyl(0,.45,0,.75,.7,.9,'#e8f1f9',16);for(const y of [.33,.62])m.cyl(0,y,0,.77,.75,.1,'#d44e47',16);
 m.sphere(0,.9,0,.7,.26,.7,'#fbfdff',12,5);m.box(0,1.2,0,.18,.34,.18,'#9fd3f0',.78);m.box(0,1.2,0,.12,.4,.12,'#d4f0ff',.2);}
function chest(m){const wood='#8a5a35',dark='#5e3b22',gold='#e3b341';
 m.box(0,.27,0,.94,.5,.62,wood);m.box(0,.03,0,1,.06,.68,dark);
 for(let i=0;i<5;i++){const a=i/4*Math.PI,y=.52+Math.sin(a)*.2,z=-Math.cos(a)*.3;m.box(0,y,z,.96,.07,.15,wood,0);}
 for(const x of [-.34,.34]){m.box(x,.3,0,.07,.56,.66,gold);for(let i=0;i<5;i++){const a=i/4*Math.PI;m.box(x,.52+Math.sin(a)*.21,-Math.cos(a)*.31,.08,.06,.14,gold);}}
 m.box(0,.44,.33,.16,.2,.05,gold);m.sphere(0,.4,.36,.03,.03,.02,dark,5,3);
 m.sphere(0,.74,0,.42,.07,.26,'#fbfdff',10,4);}
// A wooden hurdle across the running direction (+z): two posts and a striped bar at `height`.
function hurdle(m){const w=HURDLES.width,h=HURDLES.height;
 for(const x of [-w/2,w/2]){m.box(x,h/2,0,.1,h,.1,'#8c6a4f');m.box(x,.03,0,.12,.06,.8,'#6e4b35');}
 const n=10;for(let i=0;i<n;i++)m.box(-w/2+(i+.5)*w/n,h-.03,0,w/n,.12,.06,i%2?'#f6f1e6':'#d44e47');}
// Every mesh this module adds, keyed like the Babylon batches (also baked by the software path).
export function parcoursMeshes(){const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 put('parc:bumper',bollard);put('parc:chest',chest);put('parc:hurdle',hurdle);
 put('parc:comet',m=>{const s=new Mesh();treeStar(s,0,0,0);bakePart(m,s,partMatrix(0,0,0,0,0,0,.8));});
 put('parc:spark',m=>m.sphere(0,0,0,.09,.09,.09,'#ffe08a',6,4));
 // The light beam over a revealed chest: a thin glowing column that fades towards the sky.
 put('parc:beam',m=>{for(let i=0;i<5;i++)m.cyl(0,.6+i*2+1,0,.16-i*.025,.16-(i+1)*.025,2,['#fff3c4','#ffe9a0','#ffdf7a','#f7cf5a','#eec04a'][i],8);});
 return parts;}
const ease=f=>f<=0?0:f>=1?1:1-(1-f)**3;
// A knocked hurdle tips forward, lies, and stands up again before `reset` (pitch in radians).
export function hurdleTilt(age){const r=HURDLES.reset,flat=Math.PI/2*.94;
 if(!(age>=0)||age>=r)return 0;if(age<.25)return flat*ease(age/.25);if(age>r-.4)return flat*(1-ease((age-(r-.4))/.4));return flat;}
// What both renderers draw this frame: view = {bumpers, comets, chests, hurdles, down}.
export function parcoursParts(view,t,add){if(!view)return;
 if(view.bumpers)for(const [x,z,r] of ICERINK.bumpers)add('parc:bumper',partMatrix(x,0,z,0,0,0,r/.75));
 for(const [id,x,z,vx,vz] of view.comets||[]){const sp=Math.hypot(vx,vz)||1,y=1.25+Math.sin(t*3+id)*.15;add('parc:comet',partMatrix(x,y,z,t*2.2,0,0,1));
  for(let j=0;j<14;j++){const k=(j+(t*5)%1)/14,w=Math.sin(t*7+j*1.7)*.18*k;add('parc:spark',partMatrix(x-vx/sp*k*4.2-vz/sp*w,y-.05-k*.35,z-vz/sp*k*4.2+vx/sp*w,0,0,0,2.1*(1-k)+.3));}}
 for(const [id,x,z,,,age] of view.chests||[]){add('parc:chest',partMatrix(x,0,z,id*1.7,0,0,1));
  if(age>=TREASURE.reveal)add('parc:beam',partMatrix(x,0,z,t*.5,0,0,1+.08*Math.sin(t*4+id)));
  if(age>=TREASURE.reveal)for(let j=0;j<18;j++){const k=(t*.45+j/18)%1;add('parc:spark',partMatrix(x+Math.cos(j*2.4+t)*.35*(1-k),.6+k*10,z+Math.sin(j*2.4+t)*.35*(1-k),0,0,0,1.5*(1-k)+.3));}}
 if(view.hurdles){const down=new Map((view.down||[]).map(([i,age])=>[i,age]));
  for(const [i,[x,z,yaw]] of HURDLES.list.entries())add('parc:hurdle',partMatrix(x,0,z,yaw,hurdleTilt(down.has(i)?down.get(i):-1),0,1));}}
