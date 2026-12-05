// rc.18 Schneeballschlacht 2.0: power-up models, castle, HUD lines, sounds and the wiring.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {WORLD} from '../public/world-layout.js';
import {POWERUPS,CASTLE,POWER_NAMES,POWER_ICONS,GIANT_SCALE,WORN_Y,snowfightMeshes,snowfightParts,powerLine,castleLine} from '../public/snowfight.js';
import {TEAMS} from '../public/teams.js';
import {SFX_PRESETS} from '../public/sfx.js';
import {burstParticles} from '../public/visuals.js';

const src=f=>readFileSync(new URL('../public/'+f,import.meta.url),'utf8');

test('the layout carries the power-up and castle settings the server reads',()=>{
 assert.deepEqual(POWERUPS.kinds,['giant','triple','hat']);assert.deepEqual(Object.keys(POWER_NAMES),POWERUPS.kinds);assert.deepEqual(Object.keys(POWER_ICONS),POWERUPS.kinds);
 for(const k of POWERUPS.kinds)assert.ok(POWERUPS.charges[k]>=1&&POWERUPS.charges[k]<=6,k);
 assert.ok(POWERUPS.max>=2&&POWERUPS.max<=5&&POWERUPS.life>POWERUPS.every&&POWERUPS.hold>=10);
 assert.ok(POWERUPS.giantRadius>.85&&POWERUPS.giantBonus>0&&POWERUPS.giantPush>1);
 // The drawn giant ball matches the larger hit radius (a normal ball: .19 drawn, .85 hit).
 assert.ok(Math.abs(GIANT_SCALE-POWERUPS.giantRadius/.85*1.5)<.4);
 const [cx,cz]=CASTLE.pos;assert.ok(CASTLE.radius>=2.5&&CASTLE.points>=1&&CASTLE.every>=.5);
 // The castle stands on open snow: no prop inside its ring.
 for(const [x,z,w,d] of WORLD.props)assert.ok(Math.abs(x-cx)>w/2+CASTLE.radius*.6||Math.abs(z-cz)>d/2+CASTLE.radius*.6,'prop at '+x+','+z);
});

test('power-ups, the worn hat and the castle: finite, compact parts',()=>{
 const meshes=snowfightMeshes();
 for(const k of [...POWERUPS.kinds.map(k=>'power:'+k),'power:ring','power:worn','castle:ring','castle:pole','castle:flag:none',...Object.keys(TEAMS).map(t=>'castle:flag:'+t)])assert.ok(meshes.has(k),k);
 for(const [k,g] of meshes){assert.ok(g.a.length>0&&g.a.every(Number.isFinite),k);
  const reach=k==='castle:ring'?CASTLE.radius+.4:k==='castle:pole'?.6:1;
  for(let i=0;i<g.a.length;i+=9)assert.ok(Math.hypot(g.a[i],g.a[i+2])<=reach+1.2&&g.a[i+1]>-.6&&g.a[i+1]<4.5,k);}
});

test('snowfightParts places pick-ups, the castle with the holder flag and the worn hats',()=>{
 const keys=t=>{const out=[];snowfightParts(t,1.5,(k,m)=>{assert.ok(m.length===16&&m.every(Number.isFinite),k);out.push([k,m]);});return out;};
 assert.deepEqual(keys(null),[]);
 const view={powerups:[[1,10,20,'giant'],[2,-5,8,'hat'],[3,0,0,'bogus']],castle:['red',4],wearers:[{x:3,y:0,z:4,a:1,ground:.2}]};
 const out=keys(view),names=out.map(([k])=>k);
 assert.deepEqual(names.filter(k=>k.startsWith('power:')&&k!=='power:ring'&&k!=='power:worn'),['power:giant','power:hat'],'unknown kinds are skipped');
 assert.equal(names.filter(k=>k==='power:ring').length,2);assert.ok(names.includes('castle:flag:red')&&names.includes('castle:ring'));
 const giant=out.find(([k])=>k==='power:giant')[1];assert.ok(Math.abs(giant[12]-10)<1e-9&&Math.abs(giant[14]-20)<1e-9&&giant[13]>.5&&giant[13]<1);
 const hat=out.find(([k])=>k==='power:worn')[1];assert.ok(Math.abs(hat[13]-(.2+WORN_Y))<=.05,'above the head');assert.ok(Math.abs(hat[12]-3)<1e-9&&Math.abs(hat[14]-4)<1e-9);
 // No holder (or an unknown team): the white flag.
 assert.ok(keys({castle:['',0]}).some(([k])=>k==='castle:flag:none'));assert.ok(keys({castle:['purple',0]}).some(([k])=>k==='castle:flag:none'));
});

test('the worn Schutzmütze clears the tallest elf hat',async()=>{
 const {avatarMeshes}=await import('../public/avatar.js');let top=0;
 for(const [k,g] of avatarMeshes())if(k.startsWith('hat:'))for(let i=1;i<g.a.length;i+=9)top=Math.max(top,g.a[i]);
 assert.ok(1.9+top<WORN_Y,'hat tops reach '+(1.9+top).toFixed(2));assert.ok(WORN_Y<3.1,'still close to the head');
});

test('HUD lines: the own power-up and the castle',()=>{
 assert.equal(powerLine('',3),'');assert.equal(powerLine('giant',0),'');assert.equal(powerLine('nope',2),'');
 assert.match(powerLine('giant',2),/Riesenschneeball ×2 · F werfen/);assert.match(powerLine('triple',5),/Dreifachwurf ×5/);
 assert.match(powerLine('hat',1),/fängt noch einen Treffer/);assert.match(powerLine('hat',2),/fängt noch 2 Treffer/);
 const [cx,cz]=CASTLE.pos;
 assert.equal(castleLine(null,{x:0,z:0}),'');
 assert.match(castleLine(['',0],{x:cx+40,z:cz}),/Burg ist frei/);assert.match(castleLine(['',0],{x:cx,z:cz}),/Halte die Burg/);
 assert.match(castleLine(['red',7.8],{x:cx+40,z:cz,team:'blue'}),new RegExp(TEAMS.red.name+' halten die Burg · 7 s$'));
 assert.match(castleLine(['red',2],{x:cx,z:cz,team:'red'}),new RegExp('\\+'+CASTLE.points+' pro Sekunde'));
 assert.doesNotMatch(castleLine(['red',2],{x:cx,z:cz,team:'blue'}),/pro Sekunde/);
});

test('sounds, bursts and the wiring in game.js, the renderer and the server',()=>{
 for(const k of ['powerup','giantthrow','shield','castle'])assert.ok(SFX_PRESETS[k],k);
 assert.ok(burstParticles([{kind:'powerup',x:0,z:0,age:.3,seq:1},{kind:'castle',x:0,z:0,age:.3,seq:2}]).every(q=>q.key.startsWith('confetti:')));
 const game=src('game.js'),bab=src('babylon-renderer.js'),srv=readFileSync(new URL('../server.py',import.meta.url),'utf8');
 assert.match(game,/team,ride,power,powerLeft\]=a/);assert.match(game,/powerLine\(own\?\.power,own\?\.powerLeft\)\|\|castleLine\(s\.castle,own\)/);
 assert.match(game,/renderer\.snowfight=snowfightView\(\)/);assert.match(game,/fallbackSnowfight\(m,eye,frameTime\)/,'the fallback animates in seconds');
 assert.match(game,/s\[4\]==='giant'\?GIANT_SCALE:1/);
 assert.match(bab,/snowfightParts\(this\.snowfight,t,add\)/);assert.match(bab,/s\[4\]==='giant'\?GIANT_SCALE:1/);
 assert.match(srv,/self\.ride,self\.power/);assert.match(srv,/'powerups':\[q\[:4\] for q in self\.powerups\]/);
});
