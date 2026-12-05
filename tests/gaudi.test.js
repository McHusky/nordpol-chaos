// rc.18 Party-Gaudi: cannon model and pose, ice patches, Doppelsitzer placement, hints, wiring.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {WORLD} from '../public/world-layout.js';
import {GAUDI,CANNON,ICE_PATCHES,RIDE,SLIP,onPatch,gaudiMeshes,cannonParts,gaudiWorld,placePassengers,passengerParts,gaudiHint,RIDE_SEATS} from '../public/gaudi.js';
import {Mesh} from '../public/engine.js';
import {predict} from '../public/motion.js';
import {SFX_PRESETS} from '../public/sfx.js';
import {burstParticles} from '../public/visuals.js';

const src=f=>readFileSync(new URL('../public/'+f,import.meta.url),'utf8');

test('the layout carries the party settings the server reads',()=>{
 assert.deepEqual(Object.keys(GAUDI).sort(),['cannon','dance','ice','ride','slip']);
 const prop=WORLD.props.find(p=>p[6]==='cannon');assert.deepEqual(prop.slice(0,2),CANNON.pos);
 assert.ok(CANNON.cooldown>=3&&CANNON.balls>=3&&CANNON.balls<=12&&CANNON.reach>prop[2]/2);
 assert.ok(SLIP.speed>6&&SLIP.speed<9,'walking (6) never slips, running (9) can');
 assert.ok(RIDE.back>RIDE.front&&RIDE_SEATS.back<0&&RIDE_SEATS.front>0);
});

test('ice patches: on the paths, an ellipse test, drawn above the path surface',()=>{
 assert.ok(ICE_PATCHES.length>=4);
 for(const [x,z,rx,rz] of ICE_PATCHES){
  assert.ok(WORLD.paths.some(([px,pz,pw,pd])=>Math.abs(x-px)<pw/2&&Math.abs(z-pz)<pd/2),'patch on a path');
  assert.ok(onPatch(x,z)&&onPatch(x+rx*.99,z)&&onPatch(x,z-rz*.99));assert.ok(!onPatch(x+rx*.75,z+rz*.75)&&!onPatch(x+rx+.05,z));
 }
 const m=new Mesh();gaudiWorld(m);assert.ok(m.a.length>0&&m.a.every(Number.isFinite));
 for(let i=0;i<m.a.length;i+=9){const [x,y,z]=m.a.slice(i,i+3);if(ICE_PATCHES.some(([px,pz,rx,rz])=>((x-px)/(rx+.3))**2+((z-pz)/(rz+.3))**2<=1.01))assert.ok(y>.0375&&y<.06,'flat, just above the path boxes (top at .0375)');}
});

test('ice patches keep a walking elf sliding in the client prediction too',()=>{
 const run=(ice)=>{const p={x:0,z:30,y:0,ty:0,tx:0,tz:30,a:0,received:0};for(let i=0;i<10;i++)predict(p,{x:0,z:1,run:false,a:0},.05,0,0,1,ice);
  predict(p,{x:0,z:0,run:false,a:0},.05,0,0,1,ice);return p.slideZ;};
 assert.equal(run(false),0);assert.ok(run(SLIP.grip)>3,'momentum on a patch');assert.ok(run(true)>3,'and on the rink, as before');
});

test('the cannon: finite parts, aimed where the elf looked, the barrel kicks back after a shot',()=>{
 for(const [k,g] of gaudiMeshes()){assert.ok(g.a.length>0&&g.a.every(Number.isFinite),k);
  // The base stands on the ground; the barrel is relative to its trunnions.
  for(let i=0;i<g.a.length;i+=9)assert.ok(g.a[i+1]>=(k==='cannon:base'?-.01:-.6)&&g.a[i+1]<1.6&&Math.hypot(g.a[i],g.a[i+2])<1.5,k+' stays compact');}
 const pose=view=>{const out={};cannonParts(view,(k,m)=>out[k]=m);return out;};
 const rest=pose({aim:Math.PI/2,age:5}),shot=pose({aim:Math.PI/2,age:0}),none=pose(null);
 assert.deepEqual(Object.keys(rest).sort(),['cannon:barrel','cannon:base']);assert.ok(none['cannon:base'].every(Number.isFinite));
 const [cx,cz]=CANNON.pos;assert.ok(Math.abs(rest['cannon:base'][12]-cx)<1e-9&&Math.abs(rest['cannon:base'][14]-cz)<1e-9);
 // Facing +x: local +z maps to world +x.
 assert.ok(Math.abs(rest['cannon:base'][8]-1)<1e-9);
 assert.ok(shot['cannon:barrel'][12]<rest['cannon:barrel'][12]-.2,'recoil pushes the barrel back');
});

test('Doppelsitzer: the passenger sits behind the driver, who slides forward on the sled',()=>{
 const d={id:'d',x:5,z:5,y:0,a:0,heading:Math.PI/2,sledding:true,ground:.4,speed:6},p={id:'p',x:0,z:0,y:0,a:0,ride:'d'},q={id:'q',x:1,z:1,y:0,a:0,ride:'gone'};
 const actors=new Map([['p',p],['d',d],['q',q]]);placePassengers(actors);
 assert.equal(p.riding,d);assert.ok(Math.abs(p.x-(5-RIDE.back))<1e-9&&Math.abs(p.z-5)<1e-9);assert.equal(p.ground,.4);assert.equal(p.heading,Math.PI/2);
 assert.equal(d.carrying,true);assert.equal(d.riderShift,RIDE_SEATS.front);assert.equal(q.riding,null);
 d.sledding=false;placePassengers(actors);assert.equal(p.riding,null);assert.equal(d.riderShift,0);
 d.sledding=true;placePassengers(actors);const keys=[];passengerParts(p,d,0,(k,m)=>{keys.push(k);assert.ok(m.every(Number.isFinite));});assert.ok(keys.length>5);
});

test('party hints: riding, the cannon (loading, hands full), a sled to hop on',()=>{
 const [cx,cz]=CANNON.pos;
 assert.match(gaudiHint({x:0,z:0,riding:true}),/Abspringen/);
 assert.match(gaudiHint({x:cx+1.5,z:cz}),/\[ E \] Schneeballkanone/);
 assert.match(gaudiHint({x:cx+1.5,z:cz,cannon:{age:1}}),/lädt nach … 5 s/);
 assert.match(gaudiHint({x:cx+1.5,z:cz,item:'gift'}),/Hände frei/);
 assert.match(gaudiHint({x:30,z:30,sleds:[{x:31,z:30}]}),/Hinten aufspringen/);
 assert.equal(gaudiHint({x:30,z:30,sleds:[{x:31,z:30,carrying:true}]}),'');assert.equal(gaudiHint({x:30,z:30,sledding:true,sleds:[{x:31,z:30}]}),'');
});

test('sounds, bursts and the wiring in game.js and both renderers',()=>{
 for(const k of ['groupdance','slip','cannon'])assert.ok(SFX_PRESETS[k],k);
 const b=burstParticles([{kind:'groupdance',x:0,z:0,age:.3,seq:1},{kind:'cannon',x:0,z:0,age:.3,seq:2}]);assert.ok(b.every(q=>q.key.startsWith('confetti:')));
 const game=src('game.js'),bab=src('babylon-renderer.js'),srv=readFileSync(new URL('../server.py',import.meta.url),'utf8');
 assert.match(game,/stallWait,bells,team,ride\]=a/);assert.match(game,/placePassengers\(actors\)/);assert.match(game,/else if\(p\.id===id&&!p\.ride&&ws/);
 assert.match(game,/onPatch\(p\.x,p\.z\)\?SLIP\.grip:false/);assert.match(game,/fallbackCannon\(m,eye\);/);assert.match(game,/if\(p\.riding&&dist<90\)/);
 assert.match(bab,/if\(p\.riding\)\{passengerParts\(p,p\.riding,t,add\);continue;\}/);assert.match(bab,/cannonParts\(this\.gaudi,add\)/);
 assert.match(srv,/self\.bells,self\.team,self\.ride\]/);assert.match(srv,/room\.emote\(p,m\.get\('kind'\),t\)/);
});
