// rc.12: the award ceremony after the final whistle (beats, fireworks, camera) and the
// snowman discipline (deep snow, stacks, the rolled ball). Everything here is visual or a
// hint; the server (server.py) decides positions and points with the same numbers from
// world-layout.json (scripts/make_world.py).
import {Mesh} from './engine.js';
import {WORLD} from './world-layout.js';
import {tube,bakePart} from './santa.js';
import {partMatrix} from './avatar.js';
import {teamStandings} from './teams.js';

export const PODIUM=WORLD.podium,SNOW=WORLD.snowman,PATHS=WORLD.paths;
export const STEPS=Object.freeze(Object.fromEntries(PODIUM.steps.map(([place,x,z,top])=>[place,Object.freeze({x,z,top})])));
export const CEREMONY_SECONDS=26;
// Same beats as CEREMONY_BEATS in server.py: third, second, first, team, honours, end.
export const BEATS=Object.freeze([[3,7],[2,10.5],[1,14],['team',18],['awards',21],['end',CEREMONY_SECONDS]]);
export const MEDALS=Object.freeze({1:'🥇',2:'🥈',3:'🥉'});
export const TROPHY_COLORS=Object.freeze({1:'#f2c14e',2:'#c9d3dc',3:'#d08a52'});
const de=n=>Number(n).toLocaleString('de-DE');

// --- snow rules (mirrors snowy() and ball_speed() in server.py) ---------------------------
export function onPath(x,z){return PATHS.some(([px,pz,w,d])=>Math.abs(x-px)<=w/2&&Math.abs(z-pz)<=d/2);}
export function indoors(x,z){return WORLD.buildings.some(b=>b[7]&&Math.abs(x-b[1])<b[3]/2&&Math.abs(z-b[2])<b[4]/2);}
export function snowy(x,z){const [ix,iz,ir]=SNOW.ice;return x*x+z*z>SNOW.plaza**2&&(x-ix)**2+(z-iz)**2>ir*ir&&!onPath(x,z)&&!indoors(x,z);}
export function ballSpeed(r){return 1-SNOW.slow*Math.max(0,Math.min(1,(r-SNOW.start)/(SNOW.max-SNOW.start)));}
// Snapshot stack: [id, x, z, facing, [radii bottom to top], decorations].
export function stackLayout(radii){const out=[];let y=0;radii.forEach((r,i)=>{y=i?y+(radii[i-1]+r)*.8:r*.88;out.push([y,r]);});return out;}
export function stackHeight(radii){const l=stackLayout(radii).at(-1);return l?l[0]+l[1]:0;}
export const inReach=(s,x,z)=>Math.hypot(s[1]-x,s[2]-z)<=s[4][0]+SNOW.reach;
export function fits(s,r){return s[4].length<3&&r>=SNOW.min-1e-9&&r<=s[4].at(-1)-SNOW.step+1e-9;}
// The rolled ball lies in front of the elf, where the server would set it down.
export function ballCentre(p,r){return [p.x+Math.sin(p.a)*(r+.45),r*.95,p.z+Math.cos(p.a)*(r+.45)];}
const cm=r=>`Ø ${Math.round(r*200)} cm`;
// One hint line for the snowman contest (item, ball radius, stacks, what is in reach).
export function snowmanHint(p,item,r,stacks,{frost=false,pile=false}={}){
 const nearest=f=>stacks.filter(s=>f(s)&&inReach(s,p.x,p.z)).sort((a,b)=>Math.hypot(a[1]-p.x,a[2]-p.z)-Math.hypot(b[1]-p.x,b[2]-p.z))[0];
 if(item==='ball'){const s=nearest(s=>s[4].length<3);
  if(s&&fits(s,r))return `[ E ] Kugel aufsetzen · ${cm(r)}`;
  if(s&&r<SNOW.min)return `Zu klein zum Aufsetzen · mindestens ${cm(SNOW.min)} · weiterrollen`;
  if(s)return `Zu groß für diesen Schneemann · höchstens ${cm(s[4].at(-1)-SNOW.step)}`+(r>=SNOW.base?' · mit Abstand als neuer Fuß abstellen':'');
  if(r>=SNOW.base)return `[ E ] Als Fuß abstellen · ${cm(r)} · weiterrollen = mehr Punkte`;
  return `Rollen im Tiefschnee lässt die Kugel wachsen · ${cm(r)} · Fuß ab ${cm(SNOW.base)}`;}
 if(item==='deko')return nearest(s=>s[4].length===3&&s[5]<3)?`[ E ] Schneemann schmücken (+${SNOW.deco})`:'Bring die Deko zu einem fertigen Schneemann';
 if(frost)return '[ E ] Deko bei Herrn Frost holen · Nase, Hut, Schal';
 if(pile)return `[ E ] Große Schneekugel nehmen · ${cm(SNOW.pile)}`;
 return snowy(p.x,p.z)?'[ E ] Schneekugel anfangen · im Tiefschnee rollen':'Geh in den Tiefschnee abseits der Wege · dort [ E ]';
}

// --- ceremony ----------------------------------------------------------------------------------
export const ceremonyRunning=age=>Number.isFinite(age)&&age<CEREMONY_SECONDS;
export const onPodium=(c,pid,age)=>!!c&&ceremonyRunning(age)&&(c.podium||[]).some(e=>e[0]===pid);
// The caption for the current beat; missing places keep the previous caption.
export function ceremonyBeat(c,teams,age){
 let out={key:'intro',kicker:'SIEGEREHRUNG',title:'🏆 Siegerehrung am Weihnachtsbaum',sub:'Alle Wichtel versammeln sich vor dem Podest …'};
 for(const [beat,at] of BEATS){if(age<at)break;
  if(typeof beat==='number'){const h=(c?.honours||[]).find(x=>x[0]===beat);if(h)out={key:'p'+beat,kicker:beat===1?'SIEG':`PLATZ ${beat}`,title:`${MEDALS[beat]} ${h[1].join(' & ')}`,sub:`${de(h[2])} Punkte`+(beat===1?' · Herzlichen Glückwunsch!':'')};}
  else if(beat==='team'){const st=teamStandings((teams||[]).map(r=>[r.team,r.points,r.members])),best=st.filter(r=>r.rank===1&&r.points>0);
   if(best.length)out={key:'team',kicker:best.length>1?'GETEILTER TEAMSIEG':'TEAMSIEG',title:'🏆 '+best.map(r=>r.badge+' '+r.name).join(' & '),sub:`${de(best[0].points)} Teampunkte`};}
  else if(beat==='awards'){const a=c?.awards||[];if(a.length)out={key:'awards',kicker:'EHRUNGEN',title:'🎖️ Besondere Leistungen',sub:a.slice(0,3).map(x=>`${x[0]} ${x[1]}: ${x[2].join(' & ')}`).join('\n')+(a.length>3?`\n… und ${a.length-3} weitere in der Gesamtwertung`:'')};}
  else out={key:'end',kicker:'FROHE WEIHNACHTEN',title:'🎄 Danke fürs Mitspielen!',sub:''};}
 return out;
}
// Camera in front of the podium: wide while everybody gathers, closer at each place, the
// target follows the step being honoured. The audience looks north, the tree is the backdrop.
// The eye stays above the elves' heads; after the winner it drops behind the crowd and looks
// up at the fireworks above the tree.
const FOCUS=[[0,0],[7,STEPS[3].x],[10.5,STEPS[2].x],[14,STEPS[1].x],[18,0]];
const smooth=u=>u<=0?0:u>=1?1:u*u*(3-2*u);
export function ceremonyCamera(age){
 let fx=0;for(let i=0;i<FOCUS.length;i++){const [at,x]=FOCUS[i],prev=i?FOCUS[i-1][1]:x;if(age>=at)fx=prev+(x-prev)*smooth((age-at)/1.2);}
 const close=smooth((age-6)/1.5)*(1-smooth((age-17.5)/2)),lift=smooth((age-17.5)/2.5),z=STEPS[1].z,sweep=Math.sin(age*.21)*3.2*(1-close*.6);
 return {eye:[fx*.7+sweep,6.2-close*1.4-lift*2.2,z-12.5+close*4.2-lift*2],at:[fx,1.5+close*.3+lift*8,z+1.2+lift*8]};
}
// Fireworks over the tree from the first place on: deterministic by ceremony age, so every
// guest sees the same rockets. add(colour 0..4, x, y, z, scale).
export const FIREWORK=Object.freeze({start:14,every:.45,rise:1.2,life:1.9,sparks:30,rockets:56,reach:7.5});
const hash=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
// Rockets rise just behind the tree (z 2..12) and burst 13..19 m high, above its 11 m top.
export function rocket(k){return {k,at:FIREWORK.start+k*FIREWORK.every,x:-15+30*hash(k),z:2+10*hash(k+.5),h:13+6*hash(k+.25),color:Math.floor(hash(k+.75)*5)%5};}
export function fireworks(age,add){
 const {start,every,rise,life,sparks,rockets,reach:size}=FIREWORK;if(!(age>=start))return 0;let n=0;
 const first=Math.max(0,Math.floor((age-start-rise-life)/every)),last=Math.min(rockets-1,Math.floor((age-start)/every));
 for(let k=first;k<=last;k++){const r=rocket(k),a=age-r.at;if(a<0)continue;
  if(a<rise){const u=a/rise;add(r.color,r.x,r.h*(1-(1-u)**2),r.z,.7);n++;continue;}
  const s=a-rise;if(s>=life)continue;const fade=1-s/life,reach=size*(1-Math.exp(-s*2.4));
  for(let i=0;i<sparks;i++){const yy=1-2*(i+.5)/sparks,rr=Math.sqrt(1-yy*yy),phi=i*2.39996+k;add(r.color,r.x+Math.cos(phi)*rr*reach,r.h+yy*reach-2.4*s*s,r.z+Math.sin(phi)*rr*reach,fade);n++;}}
 return n;
}
// Rockets that burst in the time span (from, to]: one bang each.
export function fireworkBursts(from,to){const out=[];if(!(to>from))return out;for(let k=0;k<FIREWORK.rockets;k++){const r=rocket(k),b=r.at+FIREWORK.rise;if(b>from&&b<=to)out.push(r);}return out;}
export const SPARK_COLORS=Object.freeze(['#ffd24d','#ff4f6d','#4ee0b0','#6fb6ff','#ff9be0']);

// --- models ------------------------------------------------------------------------------------
export function trophy(m,x,y,z,place,s=1){const c=TROPHY_COLORS[place]||TROPHY_COLORS[1];
 m.box(x,y+.07*s,z,.34*s,.14*s,.34*s,'#5a3b2c');m.cyl(x,y+.2*s,z,.09*s,.05*s,.14*s,c,8);m.cyl(x,y+.4*s,z,.07*s,.24*s,.3*s,c,10);
 m.cyl(x,y+.56*s,z,.24*s,.24*s,.03*s,c,10);for(const q of [-1,1])m.sphere(x+q*.25*s,y+.42*s,z,.05*s,.11*s,.05*s,c,6,4);}
export function decoBundle(m,x,y,z){m.cyl(x-.08,y+.12,z,.07,0,.32,'#f08a2c',7);m.cyl(x+.12,y+.06,z,.16,.16,.03,'#2b2f3a',10);m.cyl(x+.12,y+.17,z,.1,.1,.2,'#2b2f3a',10);m.box(x,y+.02,z+.12,.38,.05,.1,'#d23b45');}
// Parts for one snowman, built once: balls at radius 1, details for a head or middle ball of radius 1.
export function snowmanMeshes(){const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 put('snow:ball',m=>{m.smoothSphere(0,0,0,1,1,1,'#f7fbff',12,8);for(let i=0;i<7;i++){const yy=.85-i*.27,rr=Math.sqrt(Math.max(0,1-yy*yy)),a=i*2.4;m.smoothSphere(Math.cos(a)*rr*.97,yy*.97,Math.sin(a)*rr*.97,.2,.12,.2,'#e2ecf5',6,4);}});
 put('snow:face',m=>{for(const q of [-1,1])m.sphere(q*.3,.25,.9,.1,.1,.08,'#22262e',6,4);for(let i=0;i<5;i++){const a=(i-2)*.32;m.sphere(Math.sin(a)*.5,-.3-Math.cos(a)*.08+.08,.86+Math.cos(a)*.03,.06,.06,.05,'#22262e',5,3);}});
 put('snow:nose',m=>{const cone=new Mesh();cone.cyl(0,.3,0,.13,0,.6,'#f08a2c',8);bakePart(m,cone,partMatrix(0,.05,.92,0,Math.PI/2,0,1));});
 put('snow:hat',m=>{m.cyl(0,.84,0,.86,.86,.08,'#2b2f3a',14);m.cyl(0,1.28,0,.56,.56,.82,'#2b2f3a',14);m.cyl(0,.98,0,.58,.58,.17,'#c4252f',14);m.sphere(.42,1.02,.32,.09,.09,.09,'#5fbf6b',6,4);});
 put('snow:scarf',m=>{m.cyl(0,-.86,0,.8,.8,.28,'#d23b45',14);m.cyl(0,-.86,0,.82,.82,.08,'#f3e9d9',14);m.box(.38,-1.22,.66,.24,.6,.09,'#d23b45',.2);m.box(.38,-1.42,.67,.25,.08,.1,'#f3e9d9',.2);});
 put('snow:buttons',m=>{for(const y of [.38,0,-.38])m.sphere(0,y,Math.sqrt(1-y*y)*.99,.09,.09,.06,'#22262e',6,4);});
 put('snow:arms',m=>{for(const q of [-1,1]){tube(m,[q*.82,.25,0],[q*1.95,.95,.1],.06,.03,'#6b4a33',5);tube(m,[q*1.55,.7,.07],[q*1.85,1.25,.05],.03,.015,'#6b4a33',4);}});
 return parts;
}
// Pose one stack: add(key, matrix). The face and the arms look towards the stack's facing.
export function snowmanParts(s,t,add){const [,x,z,a,radii,deco]=s,layout=stackLayout(radii);
 for(const [y,r] of layout)add('snow:ball',partMatrix(x,y,z,a,0,0,r));
 if(layout.length>=2){const [y,r]=layout[1];add('snow:buttons',partMatrix(x,y,z,a,0,0,r));if(layout.length===3)add('snow:arms',partMatrix(x,y,z,a,0,Math.sin(t*1.3+x)*.04,r));}
 if(layout.length===3){const [y,r]=layout[2];add('snow:face',partMatrix(x,y,z,a,0,0,r));
  if(deco>=1)add('snow:nose',partMatrix(x,y,z,a,0,0,r));if(deco>=2)add('snow:hat',partMatrix(x,y,z,a,-.08,.06,r));if(deco>=3)add('snow:scarf',partMatrix(x,y,z,a,0,0,r));}
}
// The rolled ball in front of an elf; roll is the accumulated rolling angle.
export function rolledBallMatrix(p,r,roll){const [x,y,z]=ballCentre(p,r);return partMatrix(x,y,z,p.a,roll,0,r);}
