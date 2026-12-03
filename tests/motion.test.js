import {test} from 'node:test';
import assert from 'node:assert/strict';
import {move,inputVector,predict,sample,appendSample,angleDelta} from '../public/motion.js';
test('world boundaries and wall collision match server footprints',()=>{
 // rc.11: the map reaches north to z=118 (Nordwiese); the old village edge z=53 is open now.
 assert.deepEqual(move(67,117,3,3),[68,118]);
 assert.deepEqual(move(67,-52,3,-3),[68,-53]);
 assert.deepEqual(move(67,52,3,3),[68,55]);
 assert.deepEqual(move(-21,-19,-3,1),[-21,-18]);
 assert.deepEqual(move(5,0,-2,2),[5,2]);
});
test('diagonal movement normalized, sprint and facing',()=>{
 const v=inputVector(new Set(['KeyW','KeyD','ShiftLeft']),0,0);
 assert.ok(Math.abs(Math.hypot(v.x,v.z)-1)<1e-10);assert.equal(v.run,true);assert.ok(v.x<0&&v.z>0);
 assert.equal(inputVector(new Set(),2,1).a,1);
});
test('remote pose interpolates and wraps angle across pi',()=>{
 const h=[{t:0,x:0,z:0,y:0,a:3.1},{t:100,x:2,z:4,y:1,a:-3.1}];
 const v=sample(h,50);assert.equal(v.x,1);assert.equal(v.z,2);assert.equal(v.y,.5);assert.ok(Math.abs(v.a-Math.PI)<.001);assert.ok(Math.abs(angleDelta(3.1,-3.1))<.1);
 assert.equal(sample(h,200).x,2);
});
test('history discards teleports and stays bounded',()=>{
 const h=[];for(let i=0;i<20;i++)appendSample(h,{t:i,x:i*.1,z:0,y:0,a:0});assert.equal(h.length,8);
 appendSample(h,{t:21,x:20,z:0,y:0,a:0});assert.equal(h.length,1);
});
test('prediction reacts immediately and remains bounded with stale packets',()=>{
 const p={x:8,z:8,y:0,a:0,tx:8,tz:8,ty:0,received:0};
 for(let t=16;t<5000;t+=16)predict(p,{x:1,z:0,a:Math.PI/2,run:false},.016,t,50);
 assert.ok(p.x>8&&p.x<11);assert.ok(p.moving);
 for(let t=5000;t<6000;t+=16)predict(p,{x:0,z:0,a:0,run:false},.016,t,50);
 assert.ok(Math.abs(p.x-8)<.01);
});
test('local correction snaps to authoritative position after large displacement',()=>{
 const p={x:35,z:30,y:0,a:0,tx:8,tz:8,ty:0,received:0};predict(p,{x:0,z:0,a:0,run:false},.016,10,0);assert.equal(p.x,8);assert.equal(p.z,8);
});
test('turbo modifier scales local movement consistently',()=>{
 const normal={x:8,z:8,y:0,a:0,tx:8,tz:8,ty:0,received:0};const turbo={...normal};const input={x:1,z:0,a:Math.PI/2,run:false};predict(normal,input,.05,50,0,1);predict(turbo,input,.05,50,0,1.25);assert.ok(turbo.x>normal.x);
});
