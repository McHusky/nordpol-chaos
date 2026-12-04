// rc.17 Rodelhang: the browser mirror of the hill and the free sleds (server.py, tests/test_rc17.py).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Mesh} from '../public/engine.js';
import {WORLD} from '../public/world-layout.js';
import {onTrack} from '../public/nordwiese.js';
import {blocked} from '../public/motion.js';
import {SLEDDING,HILL,RACKS,hillHeight,hillSlope,sledVelocity,rackNear,kmh,sledHint,sledPitch,rodelMeshes,sledParts,hillMesh,rodelWorld,SLED_SEAT} from '../public/rodel.js';
const near=(a,b,e=1e-6)=>Math.abs(a-b)<e;
const [TX,TZ]=HILL.top;
test('hill numbers come from the world layout',()=>{
 assert.equal(SLEDDING,WORLD.sledding);
 assert.deepEqual(HILL,{top:[40,85.5],height:3.6,length:16,plateau:3,back:2.4,width:9,side:2.2});
 assert.deepEqual(RACKS,[[41.7,89],[25.5,77.6],[-7,52.5],[-17,3]]);
});
test('hill heights match the Python reference points',()=>{
 // Same table as tests/test_rc17.py Profile.test_reference_heights.
 for(const [x,z,h] of [[40,85.5,3.6],[42,85.5,3.6],[32,85.5,1.8],[24,85.5,0],[45.4,85.5,0],[32,90,1.8],[32,91.1,.9],[32,92.2,0],[10,85.5,0]])assert.ok(near(hillHeight(x,z),h),`${x},${z}`);
 const [gx,gz]=hillSlope(32,85.5);assert.ok(gx>0&&near(gz,0,1e-9));
 for(let u=1;u<16;u++)for(const v of [1,3,5.5])assert.ok(near(hillHeight(TX-u,TZ+v),hillHeight(TX-u,TZ-v),1e-12));
});
test('sled velocity matches the Python reference steps',()=>{
 // Same five steps as tests/test_rc17.py Velocity.test_reference_steps.
 let p={x:32,z:85.5},v;for(let i=0;i<5;i++)v=sledVelocity(p,{x:0,z:0,run:false},.05);
 assert.ok(near(v[0],-3.495499,1e-5));assert.ok(near(v[1],0,1e-9));
 p={x:10,z:50};for(let i=0;i<5;i++)v=sledVelocity(p,{x:1,z:0,run:true},.05);assert.ok(near(v[0],3.13196,1e-5));
 // Uphill on the steep part the slope always wins, so the way up is on foot.
 p={x:TX-HILL.length/2,z:TZ};for(let i=0;i<200;i++)v=sledVelocity(p,{x:1,z:0,run:true},.05);assert.ok(v[0]<0);
 // On flat snow the sled settles at its own speed, on cleared paths slower.
 p={x:-40,z:60};for(let i=0;i<200;i++)v=sledVelocity(p,{x:1,z:0,run:false},.05);assert.ok(near(v[0],SLEDDING.speed,1e-3));
 p={x:0,z:50};for(let i=0;i<200;i++)v=sledVelocity(p,{x:1,z:0,run:false},.05);assert.ok(near(v[0],SLEDDING.speed*SLEDDING.path,1e-3));
});
test('the rack hint only shows where E really takes a sled',()=>{
 const [bx,bz]=RACKS[1];
 assert.equal(rackNear(bx,bz+SLEDDING.reach-.04),null);
 assert.deepEqual(rackNear(bx,bz+SLEDDING.reach-.06),RACKS[1]);
 assert.equal(sledHint({x:bx,z:bz+1}),'[ E ] Schlitten nehmen');
 assert.equal(sledHint({x:RACKS[0][0],z:RACKS[0][1]-1}),'[ E ] Schlitten nehmen · ab den Rodelhang hinunter!');
 assert.equal(sledHint({x:bx,z:bz+1,busy:true}),'');
 assert.equal(sledHint({x:bx,z:bz+1,clear:()=>false}),'');
 assert.equal(sledHint({x:bx,z:bz+SLEDDING.reach+.5}),'');
 for(const [x,z] of RACKS)assert.ok(!blocked(x,z+1.2),`${x},${z}`);
});
test('the ride hint shows the speed or that the way up is on foot',()=>{
 assert.equal(kmh(7.5),27);assert.equal(kmh(-1),0);
 assert.equal(sledHint({x:-40,z:60,sled:true,speed:7.5}),'🛷 27 km/h · Shift schneller · [ E ] Absteigen');
 assert.equal(sledHint({x:32,z:85.5,sled:true,speed:.5}),'⛰️ Bergauf geht es zu Fuß · [ E ] Absteigen');
 assert.equal(sledHint({x:32,z:85.5,sled:true,speed:9}),'🛷 32 km/h · Shift schneller · [ E ] Absteigen');
});
test('the sled tips nose down when it points downhill',()=>{
 assert.ok(sledPitch(32,85.5,-Math.PI/2)>.1);assert.ok(sledPitch(32,85.5,Math.PI/2)<-.1);
 assert.ok(near(sledPitch(32,85.5,0),0,1e-9));assert.equal(sledPitch(-40,60,1),-0);
});
test('sled meshes and the rider are finite and sit on the hill',()=>{
 const lib=rodelMeshes();assert.deepEqual([...lib.keys()],['rodel:sled','rodel:shadow']);
 for(const m of lib.values()){assert.ok(m.a.length>0&&m.a.length%27===0);assert.ok(m.a.every(Number.isFinite));}
 const p={id:'r1',x:32,z:85.5,y:0,a:0,heading:-Math.PI/2,ground:hillHeight(32,85.5),color:'#d44e47',skin:'#f5c6a1',hat:'elf',sledding:true,speed:8},list=[];
 sledParts(p,1.5,(key,m)=>list.push([key,m]));
 assert.equal(list[0][0],'rodel:shadow');assert.equal(list[1][0],'rodel:sled');
 assert.ok(near(list[1][1][13],p.ground));assert.ok(list.some(([k])=>k.startsWith('elf:face:')));
 for(const [,m] of list)assert.ok(m.every(Number.isFinite));
 const head=list.find(([k])=>k.startsWith('elf:head:'))[1];assert.ok(head[13]>p.ground+.5&&head[13]<p.ground+1.6);
 assert.ok(SLED_SEAT<0);
});
test('hill mesh follows the height and nothing of the Rodelhang lies on the track',()=>{
 const hill=new Mesh();hillMesh(hill);assert.ok(hill.a.length/27<1000);assert.ok(hill.a.every(Number.isFinite));
 let checked=0;for(let i=0;i<hill.a.length;i+=9){const [x,y,z]=hill.a.slice(i,i+3),h=hillHeight(x,z);if(y>0&&h>0&&near(y,h+.04,1e-9))checked++;}
 assert.ok(checked>1000);
 // Regression (rc.17 draft): the first hill reached into the inside of the east curve.
 const m=new Mesh();rodelWorld(m);assert.ok(m.a.every(Number.isFinite));
 for(let i=0;i<m.a.length;i+=9)assert.ok(!onTrack(m.a[i],m.a[i+2]),`${m.a[i]},${m.a[i+2]}`);
});
