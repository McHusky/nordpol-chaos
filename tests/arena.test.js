// rc.16 Quizshow & Schneeburg: panels, hints, mirrored rules, models and sounds, checked against
// the rules in server.py (tests/test_rc16.py runs the server side with the same numbers).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {QUIZSHOW,SNOWFORTS,FORT_BLOCKS,QUIZ_SLOTS,ESTIMATE_INDEX,speedBonus,onLine,estimateValue,estimateX,estimatePoints,blockHeight,fortPush,
 germanNumber,fortsNow,fortHps,quizPanel,estimateHint,estimateReveal,lineTicks,fortLine,fortHint,arenaMeshes,arenaParts} from '../public/arena.js';
import {WORLD,STATIONS} from '../public/world-layout.js';
import {capacity} from '../public/babylon-renderer.js';
import {SFX_PRESETS} from '../public/sfx.js';

const server=readFileSync(new URL('../server.py',import.meta.url),'utf8');
const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
const babylon=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
const go=(x,z,n)=>`→ ${n} @ ${x},${z}`;
const LINE=QUIZSHOW.line,[X0,Z0]=LINE.from,[X1]=LINE.to,W=LINE.width;
const r4=a=>a.map(v=>+v.toFixed(4));

test('numbers come from the world layout and match server.py',()=>{
 assert.deepEqual(QUIZSHOW,WORLD.quizshow);assert.deepEqual(SNOWFORTS,WORLD.snowforts);assert.equal(FORT_BLOCKS,WORLD.snowforts.blocks);
 assert.ok(server.includes("QUIZSHOW=WORLD['quizshow']; SNOWFORTS=WORLD['snowforts']; FORT_BLOCKS=SNOWFORTS['blocks']"));
 assert.ok(server.includes('QUIZ_SLOTS=6; ESTIMATE_INDEX=5'));assert.deepEqual([QUIZ_SLOTS,ESTIMATE_INDEX],[6,5]);
 // The line lies behind the answer fields A, B and C.
 for(const k of ['answerA','answerB','answerC']){const [x,z,r]=STATIONS[k];assert.ok(X0<x&&x<X1&&z+r<Z0-W/2,k);}});

test('mirrored rules give the same numbers as server.py',()=>{
 // Reference values from server.speed_bonus / estimate_value / estimate_points / fort_push with the same input.
 const win=41.666666;assert.deepEqual([0,3.3,10,20,33,34].map(a=>speedBonus(a,win)),[10,10,7,4,1,0]);
 assert.equal(speedBonus(-1,win),10,'a lagging clock never adds points');
 const xs=[-12.6,-12,-7.3,0,4.44,11.9,12.4];
 assert.deepEqual([[0,50,1],[-20,20,1],[0,3000,10],[0,600,2],[0,8000,8]].map(([lo,hi,st])=>xs.map(x=>estimateValue(x,lo,hi,st))),
  [[0,0,10,25,34,50,50],[-20,-20,-12,0,7,20,20],[0,0,590,1500,2060,2990,3000],[0,0,118,300,412,598,600],[0,0,1568,4000,5480,7968,8000]]);
 assert.deepEqual([[15,15,0,40],[16,15,0,40],[25,24,0,50],[14,10,0,40],[20,10,0,40],[1400,1700,0,3000],[4600,4608,0,8000]].map(a=>estimatePoints(...a)),
  [[35,true],[23,false],[33,true],[15,false],[0,false],[15,false],[35,true]]);
 assert.deepEqual([0,1,2,3,4].map(h=>+blockHeight(h).toFixed(6)),[0,.616875,.76125,.905625,1.05]);
 const full=FORT_BLOCKS.map(()=>SNOWFORTS.hp),B=FORT_BLOCKS,mid=(i,j)=>[(B[i][0]+B[j][0])/2,(B[i][1]+B[j][1])/2];
 const [m0x,m0z]=mid(0,1),[m12x,m12z]=mid(12,13),down12=full.map((h,i)=>i===12?0:h);
 assert.deepEqual([fortPush(B[2][0]-.15,B[2][1]-.1,full),fortPush(m0x,m0z,full),fortPush(B[0][0],B[0][1],full),fortPush(B[7][0]+.3,B[7][1]+.2,full,.5),
  fortPush(B[7][0]+.3,B[7][1]+.2,full,1.1),fortPush(m12x+.3,m12z+.2,full),fortPush(m12x+.3,m12z+.2,down12),fortPush(5,5,full)].map(r4),
  [[11.4679,11.7453],[13.5134,10.7945],[13.5134,10.7945],[12.2567,-11.3009],[12.6,-12.1],[-11.3009,-12.2567],[-11.7062,-12.1603],[5,5]]);
 assert.deepEqual([4608,-7,1440,0].map(germanNumber),['4.608','-7','1.440','0']);assert.equal(germanNumber(1.5),'1,5');
 assert.ok(server.includes("if abs(side)<1e-6: side=-(mx*nx+mz*nz)")&&game.includes('fortPush(p.x,p.z,fortHps(fortsNow(fortList)),p.y)'),'both sides push the same way');});

test('the client keeps elves out of the walls like the server',()=>{
 const full=FORT_BLOCKS.map(()=>SNOWFORTS.hp),lim=SNOWFORTS.radius+.45;
 const aims=[...FORT_BLOCKS.map(b=>b.slice(0,2)),...FORT_BLOCKS.slice(1).map((b,i)=>[FORT_BLOCKS[i],b]).filter(([a,b])=>a[3]===b[3]).map(([a,b])=>[(a[0]+b[0])/2,(a[1]+b[1])/2])];
 assert.equal(aims.length,20+16);
 for(const [ax,az] of aims){const d=Math.hypot(ax,az),ux=ax/d,uz=az/d;
  for(const sign of [1,-1]){let x=ax-sign*ux*3,z=az-sign*uz*3;
   for(let k=0;k<120;k++){[x,z]=fortPush(x+sign*ux*.05,z+sign*uz*.05,full);for(const [bx,bz] of FORT_BLOCKS)assert.ok(Math.hypot(x-bx,z-bz)>=lim-1e-6);}
   assert.ok(sign*((x-ax)*ux+(z-az)*uz)<0,'still on its own side');}}});

test('quiz panel: questions of six, the speed bonus and the estimate',()=>{
 const q={index:1,text:'Welche Farbe hat Rudolphs Nase?',answers:['Rot','Blau','Grün'],age:5,window:41.67};
 assert.deepEqual(quizPanel(q,[0,-1,-1]).split('\n'),['Frage 2/6: Welche Farbe hat Rudolphs Nase?','A: Rot · B: Blau · C: Grün','⚡ Tempo-Bonus jetzt +9 für eine richtige Antwort']);
 assert.equal(quizPanel(q,[0,-1,-1],30).split('\n')[2],`⚡ Tempo-Bonus vorbei · richtig gibt es weiter ${QUIZSHOW.points}`);
 assert.equal(quizPanel(q,[0,1,2]).split('\n')[2],'Antwort abgegeben.');
 assert.equal(quizPanel({...q,age:undefined}).split('\n').length,2,'no clock, no bonus line');
 assert.equal(quizPanel(null),'');
 const est={index:5,text:'Wie viele Tage hat der Dezember?',answers:[],estimate:[0,60,1,'']};
 assert.deepEqual(quizPanel(est,[0,-1,-1]).split('\n'),['Schätzfrage 6/6: Wie viele Tage hat der Dezember?',
  '📏 Stell dich auf den Zahlenstrahl hinter A, B und C: links 0, rechts 60','[ E ] legt deinen Tipp fest · eine Antwort',
  `Bis ${QUIZSHOW.estimate.points} Punkte je nach Abstand, Volltreffer +${QUIZSHOW.estimate.bullseyeBonus} · zählt doppelt`]);
 assert.equal(quizPanel(est,[0,5,31]).split('\n')[2],'✓ Dein Tipp steht: 31');
 assert.match(quizPanel({...est,estimate:[-20,20,1,'°C']}),/links -20 °C, rechts 20 °C/);
 assert.match(quizPanel({...est,estimate:[0,8000,8,'']}),/rechts 8\.000$/m);});

test('estimate hint offers [ E ] only well inside the line',()=>{
 const q={index:5,text:'?',answers:[],estimate:[0,60,1,'']},hint=(x,z,prog=[0,-1,-1])=>estimateHint({x,z,q,prog},go);
 assert.equal(hint(0,Z0),'[ E ] Tipp festlegen: 30');
 assert.equal(hint(X0,Z0+W/2-.06),'[ E ] Tipp festlegen: 0');
 assert.equal(hint(0,Z0+W/2-.04),go(0,Z0,'📏 Zum Zahlenstrahl'),'the server would take it, the hint stays safe');
 assert.equal(hint(X1+.44,Z0),'[ E ] Tipp festlegen: 60');assert.equal(hint(X1+.46,Z0),go(X1,Z0,'📏 Zum Zahlenstrahl'));
 assert.equal(hint(-3,10),go(-3,Z0,'📏 Zum Zahlenstrahl'));
 assert.equal(hint(0,Z0,[0,5,31]),'📏 Dein Tipp: 31 · gleich kommt die Lösung');
 assert.equal(estimateHint({x:0,z:Z0,q:{index:2,answers:['a','b','c']}},go),'');
 // Inside the margin the hint and the server's check agree (server: x0-.5<=x<=x1+.5, |z-z0|<=w/2).
 for(let x=X0-1;x<=X1+1;x+=.37)for(let z=Z0-2;z<=Z0+2;z+=.23)if(onLine(x,z,.05))assert.ok(onLine(x,z));});

test('estimate reveal: answer, own guess doubled, or the closest guess',()=>{
 const rv={index:5,estimate:[0,40,1,''],answer:15,best:[['Anna',16]]};
 assert.equal(estimateReveal(rv,[0,5,16]),'Schätzfrage: 15 · Dein Tipp 16 · +46');
 assert.equal(estimateReveal(rv,[0,5,15]),'Schätzfrage: 15 · Dein Tipp 15 · +70 · 🎯 Volltreffer!');
 assert.equal(estimateReveal(rv,[0,5,35]),'Schätzfrage: 15 · Dein Tipp 35 · leider zu weit weg');
 assert.equal(estimateReveal(rv,null),'Schätzfrage: 15 · am nächsten: Anna (16)');
 assert.equal(estimateReveal({...rv,best:[]},null),'Schätzfrage: 15');
 assert.equal(estimateReveal({index:5,estimate:[-20,20,1,'°C'],answer:0,best:[['Ben',-1]]},null),'Schätzfrage: 0 °C · am nächsten: Ben (-1 °C)');
 assert.ok(server.includes("self.emit(f'📏 Schätzfrage: {german_number(answer)}{unit}'"),'the server announces it the same way');
 assert.deepEqual(lineTicks(0,50,1).map(r4),[[0,-12],[13,-5.76],[25,0],[38,6.24],[50,12]]);
 assert.deepEqual(lineTicks(0,8000,8).map(([v])=>v),[0,2000,4000,6000,8000]);});

test('fort state, panel line and the rebuild hint',()=>{
 const fs=fortsNow([[3,2,-1],[7,0,1.5]],.5);
 assert.equal(fs.length,FORT_BLOCKS.length);assert.deepEqual([fs[3],fs[7],fs[0]],[[2,-1],[0,2],[SNOWFORTS.hp,-1]]);
 assert.deepEqual(fortHps(fs).slice(0,8),[4,4,4,2,4,4,4,0]);assert.deepEqual(fortHps(null),FORT_BLOCKS.map(()=>SNOWFORTS.hp));
 assert.deepEqual(fortsNow(null),FORT_BLOCKS.map(()=>[SNOWFORTS.hp,-1]));
 const tail=`[ E ] neben einem Block baut ihn auf (eingestürzt +${SNOWFORTS.build})`;
 assert.equal(fortLine(fortsNow([])),'🏰 Schneeburgen geben Deckung · '+tail);
 assert.equal(fortLine(fortsNow([[7,0,1]])),'🏰 Schneeburgen geben Deckung · 1 Block eingestürzt · '+tail);
 assert.equal(fortLine(fortsNow([[7,0,1],[8,0,2],[9,1,-1]])),'🏰 Schneeburgen geben Deckung · 2 Blöcke eingestürzt · '+tail);
 const [bx,bz]=FORT_BLOCKS[4],d=Math.hypot(bx,bz),at=k=>[bx-bx/d*k,bz-bz/d*k],reach=SNOWFORTS.reach;
 const heap=fortsNow([[4,0,1]]),dent=fortsNow([[4,2,-1]]);
 assert.equal(fortHint(...at(reach-.06),heap),`[ E ] Schneeblock wieder aufbauen · +${SNOWFORTS.build}`);
 assert.equal(fortHint(...at(reach-.04),heap),'','the server takes it, the hint stays safe');
 assert.equal(fortHint(...at(1),dent),'[ E ] Schneeblock ausbessern');
 assert.equal(fortHint(...at(1),fortsNow([])),'');
 assert.ok(game.includes("fortHint(own.x,own.z,fortsNow(fortList,state.paused?0:(t-arenaAt)/1000))"),'the hint uses the aged forts');});

test('arena meshes are finite, small and fit their batches',()=>{
 const parts=arenaMeshes(),keys=['arena:block:1','arena:block:2','arena:block:3','arena:block:4','arena:heap','arena:line','arena:pole','arena:star','arena:flag'];
 assert.deepEqual([...parts.keys()].sort(),keys.slice().sort());
 for(const key of keys){const m=parts.get(key);assert.ok(m.a.length>0&&m.a.every(Number.isFinite),key);assert.ok(m.a.length/9<3000,`${key}: ${m.a.length/9} vertices`);}
 const ys=m=>m.a.filter((_,i)=>i%9===1),xs=m=>m.a.filter((_,i)=>i%9===0),zs=m=>m.a.filter((_,i)=>i%9===2);
 // A block is as tall as the server's collision height (plus its soft snow cap) and stands on the ground.
 for(let hp=1;hp<=SNOWFORTS.hp;hp++){const y=ys(parts.get('arena:block:'+hp)),top=Math.max(...y);
  assert.ok(top>=blockHeight(hp)&&top<=blockHeight(hp)+.13,`block ${hp}: ${top}`);assert.ok(Math.min(...y)>-.05);}
 const line=parts.get('arena:line'),span=Math.max(...xs(line))-Math.min(...xs(line));assert.ok(span>=X1-X0+.6&&span<=X1-X0+.8,`line ${span}`);assert.ok(Math.abs(Math.max(...zs(line))-Math.min(...zs(line))-W)<.05);
 // The busiest frame: line, both markers and all blocks, some of them collapsed.
 const counts=new Map(),mats=new Map(),add=(key,mat)=>{assert.ok(parts.has(key),key);assert.equal(mat.length,16);assert.ok(mat.every(Number.isFinite));counts.set(key,(counts.get(key)||0)+1);mats.set(key,mat);};
 arenaParts({line:true,estimate:[0,50,1,''],mine:20,answer:24,forts:FORT_BLOCKS.map((_,i)=>[i%5,-1])},1.7,add);
 for(const [key,n] of counts)assert.ok(n<=capacity(key),`${key}: ${n} > ${capacity(key)}`);
 assert.equal(['arena:heap',...keys.slice(0,4)].reduce((n,k)=>n+(counts.get(k)||0),0),FORT_BLOCKS.length);
 assert.deepEqual(['arena:line','arena:flag','arena:pole','arena:star'].map(k=>counts.get(k)),[1,1,1,1]);
 const star=mats.get('arena:star');assert.ok(Math.abs(star[12]-estimateX(24,0,50))<1e-9&&Math.abs(star[14]-Z0)<1e-9&&star[13]>3.3);
 counts.clear();arenaParts({line:true,estimate:[0,50,1,''],mine:null,answer:null,forts:null},0,add);assert.deepEqual([...counts.keys()],['arena:line']);
 arenaParts(null,0,()=>assert.fail('nothing without a view'));
 assert.ok(babylon.includes('arenaParts(this.arena,t,add)')&&babylon.includes("this.groups.get('arena:star').mesh,this.groups.get('parc:beam').mesh]"),'the Babylon renderer draws and lights the arena');
 assert.ok(game.includes('fallbackArena(m,ar,eye,frameTime)')&&game.includes('...arenaMeshes()'),'the software renderer draws it too');});

test('new sounds are short, quiet and used by the server',()=>{
 for(const k of ['crumble','lockin','snowstack']){assert.ok(SFX_PRESETS[k]?.length>0,k);for(const [,,,d,v,delay] of SFX_PRESETS[k])assert.ok(d<=.5&&v<.2&&delay+d<1,k);
  assert.match(server,new RegExp(`self\\.sound\\('${k}'`));}
 assert.match(server,/self\.sound\('bell',estimate_x\(answer,lo,hi\),z0,t\)/,'a bell when the answer of the estimate is shown');});
