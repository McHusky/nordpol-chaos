import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Mesh} from '../public/engine.js';
import {appearance,COLORS,HATS,SKINS,OUTFITS,EMOTES,avatarMeshes,avatarParts,partMatrix,drawAvatarFallback} from '../public/avatar.js';
const near=(a,b)=>Math.abs(a-b)<1e-6;
const transform=(m,x,y,z)=>[m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14]];
const player=(extra={})=>({x:8,y:0,z:10,a:0,color:COLORS[0],skin:SKINS[0],hat:HATS[0],...extra});
function parts(p,t){const arr=[];avatarParts(p,t,(key,m)=>arr.push([key,m]));return arr;}
test('all 4608 combinations use a bounded shared mesh library',()=>{
 const lib=avatarMeshes();assert.equal(COLORS.length*HATS.length*SKINS.length*OUTFITS.length,4608);assert.equal(lib.size,53);
 for(const c of COLORS)for(const hat of HATS)for(const skin of SKINS)for(const outfit of OUTFITS){const list=parts(player({color:c,hat,skin,outfit}),0);assert.equal(list.length,outfit==='classic'?8:9);for(const [key,m] of list){assert.ok(lib.has(key),key);assert.ok(m.every(Number.isFinite));}}
 for(const mesh of lib.values()){assert.ok(mesh.a.length>0&&mesh.a.length%27===0);assert.ok(mesh.a.every(Number.isFinite));}
});
test('malformed cosmetic choices safely default',()=>assert.deepEqual(appearance({color:'<script>',hat:{},skin:null}),{color:COLORS[0],hat:HATS[0],skin:SKINS[0]}));
test('yaw and joint pitch rotate around pivot without translating it',()=>{
 let m=partMatrix(4,5,6,Math.PI/2);assert.ok(transform(m,0,0,1).every((v,i)=>near(v,[5,5,6][i])));assert.deepEqual(transform(m,0,0,0),[4,5,6]);
 m=partMatrix(4,5,6,0,-Math.PI/2);assert.ok(transform(m,0,-1,0).every((v,i)=>near(v,[4,5,7][i])));
});
test('walk cycle is continuous, sprint advances phase faster, idle settles',()=>{
 let p=player({moving:true});parts(p,0);parts(p,.05);assert.ok(p.animation.weight>0&&p.animation.weight<1);let phase=p.animation.phase;parts(p,.10);assert.ok(near(p.animation.phase-phase,.5));p.running=true;phase=p.animation.phase;parts(p,.15);assert.ok(near(p.animation.phase-phase,.75));p.moving=false;for(let i=1;i<=20;i++)parts(p,.15+i*.05);assert.ok(p.animation.weight<.001);
});
test('emotes and airborne poses move limbs but not gameplay coordinates',()=>{
 const p=player();const idle=parts(p,0);for(const emote of EMOTES){let q=player({emote,emoteAge:1});const poses=parts(q,0);assert.notDeepEqual(poses,idle,emote);assert.deepEqual([q.x,q.y,q.z],[8,0,10]);}assert.notDeepEqual(parts(player({y:1}),0),idle);
});
test('fallback avatar has finite transformed vertices',()=>{const m=new Mesh();drawAvatarFallback(m,player({a:2,hat:'reindeer',emote:'dance',emoteAge:1}),1);assert.ok(m.a.length>1000&&m.a.length%27===0);assert.ok(m.a.every(Number.isFinite));});

test('seated pose changes joints without changing world coordinates',()=>{let p=player({seat:'1:0'});assert.notDeepEqual(parts(p,0),parts(player(),0));assert.deepEqual([p.x,p.y,p.z],[8,0,10]);});
test('punch wind-up changes the arm pose, and knockdown lowers the head',()=>{
 const idle=parts(player(),0),punch=parts(player({punch:.19}),0),down=parts(player({knock:.65}),0);assert.notDeepEqual(punch,idle);assert.notDeepEqual(down,idle);
 const head=arr=>arr.find(([k])=>k.startsWith('elf:head:'))[1];assert.ok(head(down)[13]<.8);assert.ok(head(idle)[13]>1.4);for(const [,m] of down)assert.ok(m.every(Number.isFinite));
 assert.ok(head(parts(player({knock:.01}),0))[13]>1.4);
});
