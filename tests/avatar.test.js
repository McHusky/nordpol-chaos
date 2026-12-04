import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Mesh} from '../public/engine.js';
import {appearance,COLORS,HATS,SKINS,OUTFITS,EMOTES,avatarMeshes,avatarParts,partMatrix,drawAvatarFallback} from '../public/avatar.js';
const near=(a,b)=>Math.abs(a-b)<1e-6;
const transform=(m,x,y,z)=>[m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14]];
const player=(extra={})=>({x:8,y:0,z:10,a:0,color:COLORS[0],skin:SKINS[0],hat:HATS[0],...extra});
function parts(p,t){const arr=[];avatarParts(p,t,(key,m)=>arr.push([key,m]));return arr;}
test('all 4608 combinations use a bounded shared mesh library',()=>{
 // rc.17: ten face expressions are shared parts too (63 meshes), every elf draws one face (9/10 parts).
 const lib=avatarMeshes();assert.equal(COLORS.length*HATS.length*SKINS.length*OUTFITS.length,4608);assert.equal(lib.size,63);
 for(const c of COLORS)for(const hat of HATS)for(const skin of SKINS)for(const outfit of OUTFITS){const list=parts(player({color:c,hat,skin,outfit}),0);assert.equal(list.length,outfit==='classic'?9:10);assert.equal(list.filter(([k])=>k.startsWith('elf:face:')).length,1);for(const [key,m] of list){assert.ok(lib.has(key),key);assert.ok(m.every(Number.isFinite));}}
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
// rc.17 livelier elves: faces, idle actions and a real fall and get-up.
import {FACES,expression,idleAction,IDLE_ACTS,knockPose,seedOf,advanceAnimation} from '../public/avatar.js';
test('the face follows what the elf is doing',()=>{
 const t=10;assert.equal(FACES.length,10);
 const cases=[[{knock:.5,emote:'wave'},'dizzy'],[{emote:'wave'},'happy'],[{emote:'shiver'},'cold'],[{emote:'facepalm'},'sad'],[{emote:'dab'},'wink'],
  [{sledding:true,speed:15},'surprised'],[{sledding:true,speed:6},'happy'],[{sleigh:true,speed:14},'surprised'],[{joyUntil:t+1},'happy'],[{y:1.2},'surprised'],[{punch:.2},'focused'],[{running:true,moving:true},'focused']];
 for(const [extra,face] of cases)assert.equal(expression(player(extra),t),face,JSON.stringify(extra));
 assert.ok(['neutral','blink'].includes(expression(player(),t)));assert.equal(expression(player({joyUntil:t-.1}),t)==='happy',false);
 // Blinks are short and every elf blinks at its own moment.
 let blinks=0;for(let i=0;i<4300;i++)if(expression(player({id:'a'}),i/100)==='blink')blinks++;assert.ok(blinks>100&&blinks<200,String(blinks));
 const at=id=>{for(let i=0;i<430;i++)if(expression(player({id}),i/100)==='blink')return i;};assert.notEqual(at('a'),at('b'));
 for(const [extra] of cases)assert.ok(FACES.includes(expression(player(extra),t)));
});
test('idle actions start after three seconds still, differ between elves and fade in and out',()=>{
 assert.deepEqual(idleAction(player({id:'a'}),2.9),['',0]);assert.deepEqual(idleAction(player({id:'a'}),3+2.7),['',0]);
 const [kind,w]=idleAction(player({id:'a'}),3+1.3);assert.ok(IDLE_ACTS.includes(kind));assert.equal(w,1);
 assert.ok(idleAction(player({id:'a'}),3.05)[1]<.2);assert.ok(idleAction(player({id:'a'}),3+2.55)[1]<.2);
 assert.deepEqual(idleAction(player({id:'a'}),4.3),idleAction(player({id:'a'}),4.3));
 const kinds=new Set();for(let i=0;i<40;i++)for(let slot=0;slot<3;slot++)kinds.add(idleAction(player({id:'elf'+i}),3+slot*7+1)[0]);
 assert.deepEqual([...kinds].sort(),[...IDLE_ACTS].sort());
 for(let i=0;i<20;i++)assert.equal(idleAction(player({id:'elf'+i,item:'gift'}),4.3)[0],'look');
 assert.ok(seedOf({id:'a'})>=0&&seedOf({id:'a'})<1);assert.equal(seedOf({id:'a'}),seedOf({id:'a'}));
});
test('standing still counts up, moving, sitting or a sled resets it',()=>{
 const p=player({id:'s'});for(let i=0;i<=40;i++)advanceAnimation(p,i/10);assert.ok(Math.abs(p.animation.idle-4)<1e-9);
 for(const extra of [{moving:true},{seat:'68:0'},{sledding:true},{knock:.3},{emote:'wave'}]){const q=player({id:'s',...extra});advanceAnimation(q,0);advanceAnimation(q,.1);assert.equal(q.animation.idle,0,JSON.stringify(extra));}
});
test('a knockdown tumbles, lies and gets up again without jumps',()=>{
 assert.deepEqual(knockPose(player()),{fall:0,lift:0,flail:0,kneel:0,push:0});
 for(const total of [1.05,2.4]){let last=null,lay=0,kneel=0;
  for(let k=total;k>0;k-=.005){const pose=knockPose(player({knock:k,knockTotal:total}));
   for(const v of Object.values(pose))assert.ok(Number.isFinite(v));
   if(last)assert.ok(Math.abs(pose.fall-last.fall)<.08,`${total} ${k} ${pose.fall} ${last.fall}`);
   if(pose.fall<-1.35)lay+=.005;kneel=Math.max(kneel,pose.kneel);last=pose;}
  assert.ok(Math.abs(knockPose(player({knock:total,knockTotal:total})).fall)<.01,'starts upright');
  assert.ok(Math.abs(last.fall)<.03,'ends upright');assert.ok(kneel>.9,'pushes up over a knee');
  assert.ok(lay>total*.2,`lies on the ground for a moment (${lay})`);}
 // Without the total seen by the client a punch (1.05 s) is assumed.
 assert.deepEqual(knockPose(player({knock:.6})),knockPose(player({knock:.6,knockTotal:1.05})));
});
test('lying on the ground brings the head down, standing up lifts it again',()=>{
 const head=extra=>parts(player({id:'k',...extra}),5).find(([k])=>k.startsWith('elf:head:'))[1][13];
 assert.ok(head({})>1.5);assert.ok(head({knock:.6,knockTotal:1.05})<.7);assert.ok(head({knock:.002,knockTotal:1.05})>1.4);
 assert.equal(parts(player({id:'k',knock:.6}),5).find(([k])=>k.startsWith('elf:face:'))[0],'elf:face:dizzy');
});
