import {test} from 'node:test';
import assert from 'node:assert/strict';
import {gzipSync} from 'node:zlib';
import {orbitInput,orbitCamera,aimPoint} from '../public/camera.js';
import {clearLine} from '../public/motion.js';
import {decodeMessage} from '../public/wire.js';
import {winterDetails,burstParticles} from '../public/visuals.js';
import {avatarParts,COLORS,HATS,SKINS} from '../public/avatar.js';
const near=(a,b)=>Math.abs(a-b)<1e-8;
test('mouse sensitivity, pitch limits, and optional inverted Y',()=>{
 let [yaw,pitch]=orbitInput(0,.3,100,40,1,false);assert.ok(near(yaw,-.28));assert.ok(near(pitch,.412));
 assert.ok(orbitInput(0,.3,100,40,2,true)[1]<.3);assert.ok(orbitInput(0,.9,0,500,2,false)[1]<=.91);assert.ok(orbitInput(0,-.3,0,-500,2,false)[1]>=-.32);
});
test('camera contracts near walls and recovers smoothly in open space',()=>{
 const p={x:44,z:-25,y:0};let c=orbitCamera(null,p,-Math.PI/2,.3,8,true,.016);
 assert.ok(c.distance<2);assert.ok(clearLine(p.x,p.z,c.eye[0],c.eye[2],.18));
 let outside={x:44,z:-23,y:0};let next=orbitCamera(c,outside,Math.PI/2,.3,8,false,.016);assert.ok(next.distance>c.distance&&next.distance<7);assert.ok(next.eye.every(Number.isFinite));
 let teleport=orbitCamera(next,{x:0,z:30,y:0},Math.PI/2,.3,8,false,.016);assert.ok(teleport.distance>5);
});
test('horizontal aim point matches world yaw rather than screen center',()=>{let p={x:1,y:0,z:2};assert.deepEqual(aimPoint(p,0),[1,1.12,11]);assert.ok(near(aimPoint(p,Math.PI/2)[0],10));});
test('gzip snapshots and legacy JSON controls decode losslessly',async()=>{const state={t:'state',p:[['id','Zimtstern 🎄']],round:1};assert.deepEqual(await decodeMessage(gzipSync(JSON.stringify(state))),state);assert.deepEqual(await decodeMessage(JSON.stringify(state)),state);await assert.rejects(decodeMessage(new Uint8Array([0,1,2])));});
test('decorative meshes are finite, deterministic and within vertex budget',()=>{let a=winterDetails(),b=winterDetails();for(let key of Object.keys(a)){assert.equal(a[key].a.length%27,0);assert.ok(a[key].a.length>0&&a[key].a.length<2e6);assert.ok(a[key].a.every(Number.isFinite));assert.deepEqual(a[key].a,b[key].a);}});
test('burst particles remain finite, shrink and respect budget',()=>{let events=Array.from({length:64},(_,i)=>({seq:i,x:8,z:8,kind:i%2?'bonk':'giftpop',age:.3}));let p=burstParticles(events,50);assert.equal(p.length,50);assert.ok(p.every(e=>[e.x,e.y,e.z,e.angle,e.scale].every(Number.isFinite)));assert.ok(burstParticles([{...events[0],age:.9}])[0].scale<p[0].scale);assert.equal(burstParticles([{...events[0],age:1}]).length,0);});
test('weapon recoil and movement alter pose without changing the player position',()=>{const p={x:2,z:5,y:0,a:0,color:COLORS[0],hat:HATS[0],skin:SKINS[0],toy:'snowstorm'};let poses=[];avatarParts(p,0,(k,m)=>poses.push(m));let recoil=[];avatarParts({...p,shotPose:.8},0,(k,m)=>recoil.push(m));assert.notDeepEqual(poses,recoil);assert.deepEqual([p.x,p.y,p.z],[2,0,5]);});
