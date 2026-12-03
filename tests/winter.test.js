// rc.7 "Winterzauber": atmosphere, footprints, Krampus and music helpers.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {world} from '../public/engine.js';
import {GLOW_COLORS,splitByColors,SKY,skyDome,skyColor,snowField,Footprints} from '../public/atmosphere.js';
import {krampusMeshes,krampusParts,krampusSpawn,KRAMPUS_SECONDS} from '../public/krampus.js';
import {moodFor,MUSIC_TRACKS} from '../public/music.js';
import {BOUNDS} from '../public/world-layout.js';
import {clearLine} from '../public/motion.js';
import {existsSync} from 'node:fs';

test('village split keeps every triangle and isolates glowing windows and bulbs',()=>{
 const v=world(),{rest,glow}=splitByColors(v,GLOW_COLORS);
 assert.equal(rest.a.length+glow.a.length,v.a.length);
 assert.ok(glow.a.length>27*200,'expected many glowing triangles');
 assert.ok(rest.a.length>glow.a.length*1.5,'most of the village stays shaded');
 assert.equal(glow.a.length%27,0);
});
test('sky palettes are complete and the dome colors are finite',()=>{
 for(const w of Object.keys(SKY)){for(let y=-40;y<=180;y+=20){const c=skyColor(w,y);assert.equal(c.length,3);assert.ok(c.every(v=>Number.isFinite(v)&&v>=0&&v<=1));}}
 const dome=skyDome();assert.ok(dome.a.every(Number.isFinite));
 // Lit snow must not saturate, otherwise real-time shadows disappear.
 for(const [w,p] of Object.entries(SKY)){const cos=-p.sun[1]/Math.hypot(...p.sun);assert.ok(p.hemi+p.sunPower*cos<1.15,w);}
});
test('snow field stays flat on the playable area and only drifts beyond the fence',()=>{
 // rc.11: the bounds are asymmetric (Nordwiese in the north), so each side is checked on its own.
 const m=snowField(),a=m.a;assert.ok(a.every(Number.isFinite));let drift=0,north=0;
 for(let i=0;i<a.length;i+=9){const x=a[i],y=a[i+1],z=a[i+2];if(x>=BOUNDS[0]-1&&x<=BOUNDS[1]+1&&z>=BOUNDS[2]-1&&z<=BOUNDS[3]+1)assert.equal(y,0);else if(y>0)drift++;}
 assert.ok(drift>0);
 for(let i=0;i<a.length;i+=9)if(a[i+2]>BOUNDS[3]+2.5&&a[i+1]>0)north++;
 assert.ok(north>0,'drifts also beyond the northern fence');
});
test('footprints follow moving elves, alternate feet, expire and respect the budget',()=>{
 const f=new Footprints(20,5),p={id:'a',x:0,z:20,y:0};
 for(let i=0;i<=40;i++){p.z=20+i*.2;f.update([p],i*.1,[0,3,15]);}
 assert.ok(f.prints.length>=10&&f.prints.length<=20);
 const sides=f.prints.slice(-2).map(q=>Math.sign(q.x));assert.notEqual(sides[0],sides[1]);
 let sizes=[];f.each(4,(x,z,a,s)=>sizes.push(s));assert.ok(sizes.every(s=>s>0&&s<=1));
 f.update([],20,[0,3,15]);assert.equal(f.prints.length,0);
 // Indoors (bakery) and airborne elves leave no prints.
 const g=new Footprints();const q={id:'b',x:-34,z:-25,y:0};for(let i=0;i<20;i++){q.x=-34+i*.3;g.update([q],i*.1,[-34,3,-25]);}assert.equal(g.prints.length,0);
});
test('Krampus meshes and the whole jump-scare timeline stay finite',()=>{
 const parts=krampusMeshes();for(const [k,m] of parts){assert.ok(k.startsWith('krampus:'));assert.ok(m.a.length>0&&m.a.every(Number.isFinite),k);}
 const used=new Set();
 for(let age=0;age<KRAMPUS_SECONDS;age+=.05){krampusParts({x:3,z:4,a:1,age},age,(key,m)=>{used.add(key);assert.equal(m.length,16);assert.ok(m.every(Number.isFinite));assert.ok(parts.has(key),key);});}
 for(const k of ['krampus:body','krampus:head','krampus:eyes','krampus:jaw','krampus:arm','krampus:leg'])assert.ok(used.has(k),k);
});
test('Krampus spawns in view without crossing walls',()=>{
 for(const [x,z,yaw] of [[0,12,Math.PI],[30,-20,0],[-34,-20,Math.PI/2],[60,40,2]]){const k=krampusSpawn({x,z},yaw);assert.ok([k.x,k.z,k.a].every(Number.isFinite));const d=Math.hypot(k.x-x,k.z-z);assert.ok(d>1&&d<3.5);}
 const k=krampusSpawn({x:0,z:12},Math.PI);assert.ok(clearLine(0,12,k.x,k.z,.3));
});
test('music follows the game phase and the tracks ship with the app',()=>{
 assert.equal(moodFor(null),'off');assert.equal(moodFor({phase:'contest'}),'contest');assert.equal(moodFor({phase:'contest',paused:true}),'off');
 assert.equal(moodFor({phase:'lobby'}),'village');assert.equal(moodFor({phase:'results'}),'off');assert.equal(moodFor({phase:'final'}),'off');
 assert.equal(MUSIC_TRACKS.village.length,2,'calm village music in lobby and preparation (rc.8)');
 for(const url of [...MUSIC_TRACKS.contest,...MUSIC_TRACKS.village,'/assets/audio/krampus-roar.mp3'])assert.ok(existsSync(new URL('../public/'+url.replace('/assets/',''),import.meta.url)),url);
});
