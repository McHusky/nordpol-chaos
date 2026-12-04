// rc.15 Eisbahn, Schatzkarte & Hürdenlauf: panels, hints, mirrored rules, models and sounds,
// checked against the rules in server.py (tests/test_rc15.py).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {ICERINK,TREASURE,HURDLES,onIce,chainPoints,bumperBounce,cometStep,zoneRadius,hurdleCross,legOf,cometsNow,chestsNow,hurdlesNow,
 icePanel,iceHint,chestClue,heat,huntPanel,huntHint,racePanel,hurdleAhead,raceHint,parcoursMeshes,hurdleTilt,parcoursParts} from '../public/parcours.js';
import {WORLD,STATIONS} from '../public/world-layout.js';
import {partMatrix} from '../public/avatar.js';
import {capacity} from '../public/babylon-renderer.js';
import {SFX_PRESETS} from '../public/sfx.js';

const server=readFileSync(new URL('../server.py',import.meta.url),'utf8');
const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
const babylon=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
const go=(x,z,n)=>`→ ${n} @ ${x},${z}`;
const [CX,CZ]=ICERINK.center;

test('numbers come from the world layout and match server.py',()=>{
 assert.deepEqual(ICERINK,WORLD.icerink);assert.deepEqual(TREASURE,WORLD.treasure);assert.deepEqual(HURDLES,WORLD.hurdles);
 assert.ok(server.includes("ICERINK=WORLD['icerink']; TREASURE=WORLD['treasure']; HURDLES=WORLD['hurdles']"));
 assert.deepEqual(ICERINK.center,STATIONS.ice.slice(0,2));assert.equal(ICERINK.radius,STATIONS.ice[2]);
 assert.ok(server.includes("read_text(encoding='utf-8')"),'the server reads the umlauts of the clues as UTF-8');
 assert.equal(chestClue(0),'Wo Herr Frost mit seiner Möhrennase Wache hält');});

test('mirrored rules give the same numbers as server.py',()=>{
 // Values from server.comet_step / bumper_bounce with the same input (tests/test_rc15.py runs the server side).
 let c=[36,25,1.2,4.3];const out=[];for(let i=0;i<80;i++){c=cometStep(...c,.05);if(i%20===19)out.push(c.map(v=>+v.toFixed(4)));}
 assert.deepEqual(out,[[37.2,29.3,1.2,4.3],[38.4,33.6,1.2,4.3],[39.576,37.8832,-4.451,.3443],[35.125,38.2275,-4.451,.3443]]);
 assert.deepEqual(bumperBounce(36.3,34.9,-1,-5).map(v=>+v.toFixed(4)),[36.4269,35.2807,2.04,4.12,5.0596]);
 assert.deepEqual(bumperBounce(20,20,1,1),[20,20,1,1,0]);
 assert.equal(zoneRadius(0),16);assert.equal(zoneRadius(22.5),11);assert.equal(zoneRadius(900),6);
 assert.deepEqual([chainPoints(5,1),chainPoints(5,3),chainPoints(20,9),chainPoints(5,0)],[5,9,28,5]);
 assert.equal(onIce(CX,CZ+ICERINK.radius-.01),true);assert.equal(onIce(CX,CZ+ICERINK.radius),false);assert.equal(onIce(CX,CZ,.2),false);
 assert.deepEqual([legOf(0),legOf(1),legOf(8),legOf(9)],[7,0,7,0]);
 for(const h of HURDLES.list){const [x,z,yaw]=h,ux=Math.sin(yaw),uz=Math.cos(yaw);
  assert.equal(hurdleCross(h,x-ux*.3,z-uz*.3,x+ux*.3,z+uz*.3),true);assert.equal(hurdleCross(h,x+ux*.3,z+uz*.3,x-ux*.3,z-uz*.3),false);}
 assert.ok(server.includes("if not a<0<=b: return False")&&game.includes('onIce(p.x,p.z,p.y)'),'both sides use the same checks');});

test('between snapshots comets glide on, chests and fallen hurdles age',()=>{
 const list=[[1,36,25,1.2,4.3]];assert.deepEqual(cometsNow(list,0),list);
 const later=cometsNow(list,.1)[0];assert.ok(Math.abs(later[1]-36.12)<1e-9&&Math.abs(later[2]-25.43)<1e-9);
 assert.deepEqual(cometsNow(null,1),[]);
 assert.deepEqual(chestsNow([[1,2,3,4,5,10,0]],.5),[[1,2,3,4,5,10.5,0]]);
 assert.deepEqual(hurdlesNow([[2,1],[3,HURDLES.reset-.1]],.2),[[2,1.2]]);});

test('ice panel and hints offer [ E ] only inside the server reach',()=>{
 const p=icePanel(null).split('\n');
 assert.equal(p[0],`⭐ Sterne +${ICERINK.star} · ☄️ Kometen +${ICERINK.cometPoints} · jeder weitere Fang binnen ${ICERINK.chain} s: +${ICERINK.chainStep} pro Glied (bis +8)`);
 assert.match(p[1],/Schneepollern/);
 assert.match(icePanel([3,2.04]),/⛸️ Kette ×3 · nächster Fang \+6 extra · noch 2,0 s$/);
 assert.match(icePanel([5,1]),/nächster Fang \+8 extra/);
 assert.doesNotMatch(icePanel([2,0]),/Kette ×2/,'an expired chain is not shown');
 const comets=[[1,CX,CZ-5,1,0]],stars=[[0,CX+5,CZ]],r=ICERINK.cometReach,hint=(x,z,chain=null)=>iceHint({x,z,stars,comets,chain},go);
 assert.equal(hint(CX,CZ-5+r-.06),`[ E ] Komet fangen · +${ICERINK.cometPoints}`);
 assert.notEqual(hint(CX,CZ-5+r-.04),`[ E ] Komet fangen · +${ICERINK.cometPoints}`);
 assert.equal(hint(CX,CZ-5+r-.06,[2,1.5]),`[ E ] Komet fangen · +${ICERINK.cometPoints+2*ICERINK.chainStep}`);
 assert.equal(hint(CX+5-2.14,CZ),'[ E ] Stern sammeln · +5');
 assert.equal(hint(CX,CZ-ICERINK.radius-3),go(CX,CZ,'⛸️ Eis-Arena'));
 assert.equal(hint(CX,CZ-1),go(CX,CZ-5,`☄️ Komet +${ICERINK.cometPoints}`));
 assert.ok(server.includes("(p.x-c[1])**2+(p.z-c[2])**2<=reach")&&server.includes("ICERINK['cometReach']**2"),'server reach for comets');});

test('hunt panel, clues, heat and the light beam hint',()=>{
 const chests=[[7,10,10,12,9,5,3],[8,-30,-40,-31,-40,TREASURE.reveal,6]];
 const p=huntPanel(chests).split('\n');
 assert.equal(p[0],`🗝️ 2 Schatztruhen · je +${TREASURE.points} · Kreis auf der Karte wird kleiner, nach ${TREASURE.reveal} s zeigt ein Lichtstrahl die Truhe`);
 assert.equal(p[1],`1. ${chestClue(3)} · Kreis ${Math.round(zoneRadius(5))} m`);
 assert.equal(p[2],`2. ${chestClue(6)} · ✨ Lichtstrahl`);
 assert.equal(p.at(-1),`⭐ Goldene Sterne +${TREASURE.star} findest du auch auf der Karte.`);
 assert.match(huntPanel([]),/^🗝️ 0 Schatztruhen/);
 assert.deepEqual([heat(4.9),heat(9.9),heat(17.9),heat(18)],['🔥 heiß!','♨️ warm','🌤️ lauwarm','❄️ kalt']);
 const hint=(x,z,list=chests,stars=[])=>huntHint({x,z,chests:list,stars},go),r=TREASURE.reach;
 assert.equal(hint(10+r-.06,10),`[ E ] Schatztruhe öffnen · +${TREASURE.points}`);
 assert.notEqual(hint(10+r-.04,10),`[ E ] Schatztruhe öffnen · +${TREASURE.points}`);
 assert.equal(hint(13,11),`🗝️ ${chestClue(3)} · 🔥 heiß!`,'inside the circle: heat by the hidden chest');
 assert.equal(hint(12,18),`🗝️ ${chestClue(3)} · ♨️ warm`);assert.equal(hint(12,22),`🗝️ ${chestClue(3)} · 🌤️ lauwarm`);
 assert.equal(hint(50,9),go(12,9,'🗝️ '+chestClue(3)),'outside the circle: the way to it');
 assert.equal(hint(-36,-44),go(-30,-40,`✨ Schatztruhe im Lichtstrahl · +${TREASURE.points}`),'a revealed chest is shown directly');
 assert.equal(hint(0,0,[],[[1,1,1]]),`[ E ] Stern sammeln · +${TREASURE.star}`);
 assert.equal(hint(0,0,[],[[1,9,0]]),go(9,0,`⭐ Stern +${TREASURE.star}`));
 assert.equal(hint(0,0,[],[]),'Suche goldene Sterne');
 assert.equal(hint(13,11,chests,[[1,20,11]]),`🗝️ ${chestClue(3)} · 🔥 heiß! · Stern 7 m`);
 assert.ok(server.includes("TREASURE['reach']**2"),'server reach for chests');});

test('race panel, hurdle warning and checkpoint hint',()=>{
 const p=racePanel([10,12.34,0],null).split('\n');
 assert.equal(p[0],'Checkpoint 3 / 8 · Runden: 1');assert.equal(p[1],'⏱️ Diese Runde: 12,3 s');
 assert.equal(p[2],`🚧 8 Hürden: mit der Leertaste sauber drüber +${HURDLES.points} · zu tief = stolpern`);
 assert.equal(racePanel([0,-1,0],null).split('\n')[1],'⏱️ Die Zeit läuft ab deiner ersten vollen Runde');
 assert.equal(racePanel([17,3,41.25],['Holly',39.8]).split('\n')[1],'⏱️ Diese Runde: 3,0 s · Bestzeit 41,3 s · Rekord: Holly 39,8 s');
 const h=HURDLES.list[2],[x,z,yaw]=h,ux=Math.sin(yaw),uz=Math.cos(yaw),cp=3;
 assert.deepEqual(hurdleAhead(x-ux*5,z-uz*5,cp).map(v=>Math.round(v*100)/100),[2,5]);
 assert.equal(hurdleAhead(x+ux*1,z+uz*1,cp),null,'behind it');
 assert.equal(hurdleAhead(x-ux*5,z-uz*5,cp+1),null,'another leg');
 assert.equal(raceHint({x:x-ux*5,z:z-uz*5,checkpoint:cp},go),`🚧 Hürde in 5 m · [ Leertaste ] springen · sauber +${HURDLES.points}`);
 assert.equal(raceHint({x:x-ux*5,z:z-uz*5,checkpoint:cp,down:[[2,1]]},go),'🚧 Die Hürde liegt um · einfach weiterlaufen');
 const [nx,nz]=WORLD.race[0];assert.equal(raceHint({x:nx+1,z:nz,checkpoint:0},go),'Checkpoint durchlaufen!');
 assert.equal(raceHint({x:nx+20,z:nz+30,checkpoint:8},go),go(nx,nz,'Checkpoint'));
 assert.ok(game.includes("msg=racePanel(s.progress?.[id],s.runRecord)")&&game.includes("msg=huntPanel(s.chests||[])")&&game.includes("msg=icePanel(s.progress?.[id])"));
 assert.ok(game.includes("['race','hunt','ice','quiz',"),'the challenge panel shows during the ice contest');
 assert.ok(game.includes('🚧 Über die Hürde gestolpert!'));});

test('a knocked hurdle tips forward, lies and stands up again',()=>{
 const r=HURDLES.reset,flat=Math.PI/2*.94;
 assert.equal(hurdleTilt(-1),0);assert.equal(hurdleTilt(r),0);assert.equal(hurdleTilt(NaN),0);
 assert.equal(hurdleTilt(.25),flat);assert.equal(hurdleTilt(r-.4),flat);
 for(let a=0;a<.25;a+=.05)assert.ok(hurdleTilt(a)<=hurdleTilt(a+.05)+1e-12);
 for(let a=r-.4;a<r-.05;a+=.05)assert.ok(hurdleTilt(a+.05)<=hurdleTilt(a)+1e-12);
 // Forward: with a positive pitch the top of the hurdle moves in running direction.
 for(const [x,z,yaw] of HURDLES.list){const m=partMatrix(x,0,z,yaw,flat,0,1),top=[m[4],m[6]];assert.ok(top[0]*Math.sin(yaw)+top[1]*Math.cos(yaw)>.99);}});

test('parcours meshes are finite, small and fit their batches',()=>{
 const parts=parcoursMeshes();
 for(const key of ['parc:bumper','parc:chest','parc:hurdle','parc:comet','parc:spark','parc:beam']){const m=parts.get(key);assert.ok(m,key);
  assert.ok(m.a.length>0&&m.a.every(Number.isFinite),key);assert.ok(m.a.length/9<3000,`${key}: ${m.a.length/9} vertices`);}
 // The busiest frames: all comets on the ice, every chest revealed, all hurdles with some down.
 const counts=new Map(),count=(key,mat)=>{assert.ok(parts.has(key),key);assert.equal(mat.length,16);assert.ok(mat.every(Number.isFinite));counts.set(key,(counts.get(key)||0)+1);};
 parcoursParts({bumpers:true,comets:Array.from({length:ICERINK.maxComets},(_,i)=>[i,CX+i,CZ,3,1])},1.7,count);
 const ice=new Map(counts);counts.clear();
 parcoursParts({chests:Array.from({length:TREASURE.maxChests},(_,i)=>[i,i*5,10,0,0,TREASURE.reveal+1,i])},1.7,count);
 const hunt=new Map(counts);counts.clear();
 parcoursParts({hurdles:true,down:[[0,.1],[3,1]]},1.7,count);
 for(const c of [ice,hunt,counts])for(const [key,n] of c)assert.ok(n<=capacity(key),`${key}: ${n} > ${capacity(key)}`);
 assert.equal(ice.get('parc:bumper'),ICERINK.bumpers.length);assert.equal(hunt.get('parc:beam'),TREASURE.maxChests);assert.equal(counts.get('parc:hurdle'),HURDLES.list.length);
 parcoursParts(null,0,()=>assert.fail('nothing without a view'));
 assert.ok(babylon.includes('parcoursParts(this.parcours,t,add)')&&babylon.includes("this.groups.get('parc:beam').mesh]"),'the Babylon renderer draws and lights the parcours');
 assert.ok(game.includes('fallbackParcours(m,pc,eye,frameTime)')&&game.includes('...parcoursMeshes()'),'the software renderer draws it too');});

test('new sounds are short, quiet and used by the server',()=>{
 for(const k of ['comet','bump','chest','hurdle','hop']){assert.ok(SFX_PRESETS[k]?.length>0,k);for(const [,,,d,v,delay] of SFX_PRESETS[k])assert.ok(d<=.5&&v<.2&&delay+d<1,k);
  assert.match(server,new RegExp(`self\\.sound\\('${k}'`));}});
