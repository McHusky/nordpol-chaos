// rc.12: award ceremony (beats, camera, fireworks), snowman models and hints, and the snow
// rules shared with server.py (tests/test_rc12.py checks the same reference numbers).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {PODIUM,SNOW,STEPS,BEATS,CEREMONY_SECONDS,onPath,indoors,snowy,ballSpeed,stackLayout,stackHeight,fits,ballCentre,snowmanHint,ceremonyRunning,onPodium,ceremonyBeat,ceremonyCamera,FIREWORK,rocket,fireworks,fireworkBursts,SPARK_COLORS,trophy,decoBundle,snowmanMeshes,snowmanParts,rolledBallMatrix} from '../public/festive.js';
import {capacity} from '../public/babylon-renderer.js';
import {Mesh} from '../public/engine.js';
import {blocked} from '../public/motion.js';
import {SFX_PRESETS} from '../public/sfx.js';

const server=readFileSync(new URL('../server.py',import.meta.url),'utf8');
const close=(a,b,eps=1e-9)=>Math.abs(a-b)<eps;

test('snow rules give the same reference points as server.py (tests/test_rc12.py)',()=>{
 let n=0;for(let x=-66;x<67;x+=3)for(let z=-51;z<117;z+=3)if(snowy(x,z))n++;
 // rc.18: 2015 -> 1997, the grid points inside the two walkable rooms are indoors now.
 assert.equal(n,1997);
 for(const [x,z] of [[0,5],[12,0],[0,-25],[0,26],[36,34],[-34,-25],[34,-25],[-3.25,40]])assert.equal(snowy(x,z),false,`${x},${z}`);
 for(const [x,z] of [[-30,40],[-40,30],[30,-45],[50,45],[-30,37.25]])assert.equal(snowy(x,z),true,`${x},${z}`);
 assert.deepEqual([.3,.7,1.1,1.5].map(r=>Math.round(ballSpeed(r)*1e6)/1e6),[1,.825,.65,.65]);
 assert.ok(indoors(-34,-25)&&indoors(34,-25)&&!indoors(-42,14));
 assert.ok(onPath(0,-25)&&!onPath(-30,40));
});

test('ceremony beats, length and rating cooldown match server.py',()=>{
 const sec=Number(server.match(/^CEREMONY_SECONDS=([\d.]+)/m)[1]);assert.equal(CEREMONY_SECONDS,sec);
 const raw=server.match(/^CEREMONY_BEATS=\((.*)\)$/m)[1];
 const beats=[...raw.matchAll(/\(([^,()]+),([^,()]+)\)/g)].map(([,b,a])=>[/^\d+$/.test(b)?Number(b):b.replace(/'/g,''),a==='CEREMONY_SECONDS'?sec:Number(a)]);
 assert.deepEqual(beats,BEATS.map(b=>[...b]));
 assert.equal(Number(server.match(/^RATE_COOLDOWN=([\d.]+)/m)[1]),.2);
 assert.ok(ceremonyRunning(0)&&ceremonyRunning(CEREMONY_SECONDS-1e-6));
 for(const age of [CEREMONY_SECONDS,NaN,null,undefined])assert.equal(ceremonyRunning(age),false,String(age));
 const c={podium:[['a',1],['b',2]]};
 assert.ok(onPodium(c,'b',3));assert.equal(onPodium(c,'z',3),false);assert.equal(onPodium(c,'a',CEREMONY_SECONDS),false);assert.equal(onPodium(null,'a',3),false);
});

test('the podium steps are solid, rise towards first place and can be stood on',()=>{
 assert.deepEqual(Object.keys(STEPS).map(Number),[1,2,3]);
 assert.ok(STEPS[1].top>STEPS[2].top&&STEPS[2].top>STEPS[3].top);
 for(const k of [1,2,3]){const s=STEPS[k];assert.equal(blocked(s.x,s.z),true,`step ${k}`);assert.equal(blocked(s.x,s.z,.45,s.top),false,`on step ${k}`);}
 // The audience stands south of the steps and is not blocked in its first row.
 const a=PODIUM.audience;assert.ok(a.z<STEPS[1].z-3&&a.row<0);
 for(let c=0;c<a.columns;c++)assert.equal(blocked((c-(a.columns-1)/2)*a.spacing,a.z),false,`column ${c}`);
});

test('the ceremony caption follows the beats and keeps the last place when one is missing',()=>{
 const awards=[['❄️','Schneeball-Ass',['Anna'],'3 Treffer'],['📏','Weitester Wurf',['Bo'],'40 m'],['🛷','Schnellste Schlittenrunde',['Cy'],'40,0 s'],['🔔','Glöckchen-Finder',['Di'],'2 Glöckchen']];
 const c={honours:[[1,['Anna'],4200],[3,['Bo','Cy'],1500]],podium:[['a',1]],awards};
 const teams=[{team:'red',name:'Rote Zipfel',points:300,members:2},{team:'green',name:'Grüne Tannen',points:300,members:2},{team:'blue',name:'Blaue Eiszapfen',points:10,members:2}];
 assert.equal(ceremonyBeat(c,teams,0).key,'intro');assert.equal(ceremonyBeat(c,teams,6.99).key,'intro');
 assert.deepEqual(ceremonyBeat(c,teams,7),{key:'p3',kicker:'PLATZ 3',title:'🥉 Bo & Cy',sub:'1.500 Punkte'});
 assert.equal(ceremonyBeat(c,teams,10.5).key,'p3');
 assert.deepEqual(ceremonyBeat(c,teams,14),{key:'p1',kicker:'SIEG',title:'🥇 Anna',sub:'4.200 Punkte · Herzlichen Glückwunsch!'});
 assert.deepEqual(ceremonyBeat(c,teams,18),{key:'team',kicker:'GETEILTER TEAMSIEG',title:'🏆 🔴 Rote Zipfel & 🟢 Grüne Tannen',sub:'300 Teampunkte'});
 assert.equal(ceremonyBeat(c,[teams[2]],18).kicker,'TEAMSIEG');
 assert.equal(ceremonyBeat(c,[],18).key,'p1','no teams: the winner stays');
 const aw=ceremonyBeat(c,teams,21);assert.equal(aw.key,'awards');assert.equal(aw.sub.split('\n').length,4);assert.match(aw.sub,/… und 1 weitere in der Gesamtwertung$/);
 assert.equal(ceremonyBeat(c,teams,CEREMONY_SECONDS).key,'end');
 assert.equal(ceremonyBeat(null,null,15).key,'intro');
});

test('the ceremony camera stays above the crowd and looks north at the podium',()=>{
 for(let age=-1;age<=40;age+=.05){const {eye,at}=ceremonyCamera(age);
  assert.ok([...eye,...at].every(Number.isFinite),`age ${age}`);
  assert.ok(eye[1]>=3.9,`eye too low at ${age}: ${eye[1]}`);
  assert.ok(at[2]>eye[2]+5&&eye[2]<STEPS[1].z-6,`age ${age}`);}
 // Close-up on the winner, then the view rises to the fireworks.
 const win=ceremonyCamera(16),sky=ceremonyCamera(23);assert.ok(close(win.at[0],STEPS[1].x,1e-6));assert.ok(sky.at[1]>8&&sky.at[1]>win.at[1]);
});

test('fireworks are deterministic, burst above the tree and fit the spark batches',()=>{
 assert.equal(fireworks(FIREWORK.start-.01,()=>assert.fail('too early')),0);
 for(let k=0;k<FIREWORK.rockets;k++){const r=rocket(k);assert.ok(r.h>=13&&r.h<=19&&Math.abs(r.x)<=15&&r.z>=2&&r.z<=12&&r.color>=0&&r.color<SPARK_COLORS.length,`rocket ${k}`);}
 const run=age=>{const out=[];fireworks(age,(...a)=>out.push(a));return out;};
 assert.deepEqual(run(17.3),run(17.3));
 let most=0;
 for(let age=FIREWORK.start;age<FIREWORK.start+FIREWORK.rockets*FIREWORK.every+4;age+=.05){const per=new Array(SPARK_COLORS.length).fill(0);
  for(const [c,x,y,z,s] of run(age)){per[c]++;assert.ok([x,y,z,s].every(Number.isFinite)&&s>=0&&s<=1);}
  most=Math.max(most,...per);}
 assert.ok(most>FIREWORK.sparks&&most<=capacity('spark:0'),`most sparks of one colour: ${most}`);
 assert.equal(run(FIREWORK.start+FIREWORK.rockets*FIREWORK.every+FIREWORK.rise+FIREWORK.life).length,0,'the show ends');
 // Each rocket bangs exactly once, at the end of its rise, in (from, to] windows.
 const seen=new Map();for(let t=0;t<60;t=Math.round((t+.05)*100)/100)for(const r of fireworkBursts(t,Math.round((t+.05)*100)/100))seen.set(r.k,(seen.get(r.k)||0)+1);
 assert.equal(seen.size,FIREWORK.rockets);assert.ok([...seen.values()].every(n=>n===1));
 const b=rocket(3).at+FIREWORK.rise;assert.equal(fireworkBursts(b-.01,b).length,1);assert.equal(fireworkBursts(b,b+.01).length,0);
 assert.deepEqual(fireworkBursts(5,5),[]);assert.deepEqual(fireworkBursts(20,10),[]);
});

test('snowman parts are finite and follow the size, completion and decoration',()=>{
 const parts=snowmanMeshes();
 assert.deepEqual([...parts.keys()].sort(),['snow:arms','snow:ball','snow:buttons','snow:face','snow:hat','snow:nose','snow:scarf']);
 for(const [k,g] of parts){assert.ok(g.a.length>0&&g.a.length%27===0&&g.a.every(Number.isFinite),k);}
 const pose=(radii,deco)=>{const used=[];snowmanParts([1,-30,40,Math.PI,radii,deco],2.5,(k,m)=>{assert.ok(parts.has(k)&&m.length===16&&m.every(Number.isFinite),k);used.push(k);});return used.sort();};
 assert.deepEqual(pose([.8],0),['snow:ball']);
 assert.deepEqual(pose([.8,.6],0),['snow:ball','snow:ball','snow:buttons']);
 assert.deepEqual(pose([.8,.6,.45],0),['snow:arms','snow:ball','snow:ball','snow:ball','snow:buttons','snow:face']);
 assert.deepEqual(pose([.8,.6,.45],3),['snow:arms','snow:ball','snow:ball','snow:ball','snow:buttons','snow:face','snow:hat','snow:nose','snow:scarf']);
 // Balls sit on each other: the base touches the snow, each ball overlaps the one below.
 const l=stackLayout([.8,.6,.45]);assert.ok(close(l[0][0],.8*.88));
 for(let i=1;i<l.length;i++){const gap=l[i][0]-l[i-1][0];assert.ok(gap>0&&gap<l[i][1]+l[i-1][1]);}
 assert.ok(close(stackHeight([.8,.6,.45]),l[2][0]+.45));assert.equal(stackHeight([]),0);
 const p={x:1,z:2,a:Math.PI/2},[bx,by,bz]=ballCentre(p,.5);assert.ok(close(bx,1.95)&&close(by,.475)&&close(bz,2,1e-9));
 assert.ok(rolledBallMatrix(p,.5,3.2).every(Number.isFinite));
 const m=new Mesh();trophy(m,0,1,0,2);decoBundle(m,1,0,0);assert.ok(m.a.length>0&&m.a.every(Number.isFinite));
 // Up to 80 snowmen (three balls) and one rolled ball per elf in the visible range.
 assert.ok(capacity('snow:ball')>=SNOW.limit*3);
});

test('snowman hints match the server rules',()=>{
 const stack=[1,-30,40,0,[.8],0],done=[2,-36,40,0,[.8,.6,.45],1],full=[3,-42,40,0,[.8,.6,.45],3];
 const at=(x,z)=>({x,z,a:0});
 assert.equal(snowmanHint(at(-30,38),'ball',.7,[stack]),'[ E ] Kugel aufsetzen · Ø 140 cm');
 assert.equal(snowmanHint(at(-30,38),'ball',.35,[stack]),'Zu klein zum Aufsetzen · mindestens Ø 80 cm · weiterrollen');
 assert.equal(snowmanHint(at(-30,38),'ball',.75,[stack]),'Zu groß für diesen Schneemann · höchstens Ø 140 cm · mit Abstand als neuer Fuß abstellen');
 assert.equal(snowmanHint(at(-30,38),'ball',.75,[[1,-30,40,0,[.8,.65],0]]),'Zu groß für diesen Schneemann · höchstens Ø 110 cm · mit Abstand als neuer Fuß abstellen');
 assert.equal(snowmanHint(at(-30,30),'ball',.8,[stack]),'[ E ] Als Fuß abstellen · Ø 160 cm · weiterrollen = mehr Punkte');
 assert.equal(snowmanHint(at(-30,30),'ball',.5,[]),'Rollen im Tiefschnee lässt die Kugel wachsen · Ø 100 cm · Fuß ab Ø 140 cm');
 // Same reach as the server: base radius + reach.
 assert.equal(snowmanHint(at(-30,40-.8-SNOW.reach+.01),'ball',.7,[stack]).startsWith('[ E ] Kugel aufsetzen'),true);
 assert.equal(snowmanHint(at(-30,40-.8-SNOW.reach-.01),'ball',.7,[stack]).startsWith('[ E ] Kugel aufsetzen'),false);
 assert.ok(fits(stack,.7)&&!fits(stack,.71)&&!fits(stack,SNOW.min-.01)&&!fits(done,.4));
 assert.equal(snowmanHint(at(-36,38),'deko',0,[done,full]),'[ E ] Schneemann schmücken (+5)');
 assert.equal(snowmanHint(at(-42,38),'deko',0,[full]),'Bring die Deko zu einem fertigen Schneemann');
 assert.equal(snowmanHint(at(-20,34),'',0,[],{frost:true}),'[ E ] Deko bei Herrn Frost holen · Nase, Hut, Schal');
 assert.equal(snowmanHint(at(-48,25),'',0,[],{pile:true}),'[ E ] Große Schneekugel nehmen · Ø 90 cm');
 assert.equal(snowmanHint(at(-30,40),'',0,[]),'[ E ] Schneekugel anfangen · im Tiefschnee rollen');
 assert.equal(snowmanHint(at(0,30),'',0,[]),'Geh in den Tiefschnee abseits der Wege · dort [ E ]');
});

test('ceremony and snowman sounds stay short and the HUD has the ceremony and rating panels',()=>{
 for(const k of ['fanfare','firework','snowstack']){assert.ok(SFX_PRESETS[k]?.length>0,k);for(const [,,,d,,delay] of SFX_PRESETS[k])assert.ok(d<=.5&&delay+d<1,k);}
 const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
 for(const id of ['ceremony','ceremonyKicker','ceremonyTitle','ceremonySub','ceremonyActions','ceremonySkip','resultAwards','rating','ratingRows'])assert.match(html,new RegExp(`id="${id}"`),id);
 assert.equal((html.match(/<kbd>/g)||[]).length,19);
});
