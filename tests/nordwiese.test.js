// rc.11 "Nordwiese": sleigh track, tree toss, Santa models and the sleigh prediction.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {TRACK,TOSS,SANTA,TRACK_LENGTH,HALF_WIDTH,GATES,trackPoint,trackOffset,trackCoords,onTrack,gateS,gateHit,gridSlot,boostPads,raceKey,tossPower,tossDistance,tossFlight,FIR_PILES} from '../public/nordwiese.js';
import {santaMeshes,reindeerMeshes,sleighMeshes,firMeshes,santaParts,sleighTeamParts,reindeerParts,santaFlight,flyingSantaParts,bakePart,SANTA_DROP_AGE,SANTA_FLIGHT_SECONDS,SEAT_BACK} from '../public/santa.js';
import {firCarry} from '../public/babylon-renderer.js';
import {Mesh,world} from '../public/engine.js';
import {blocked,sleighVelocity,predict} from '../public/motion.js';
import {BOUNDS,STATIONS} from '../public/world-layout.js';
import {SFX_PRESETS} from '../public/sfx.js';

const close=(a,b,eps=1e-3)=>Math.abs(a-b)<eps;

test('track formulas give the same reference points as server.py (tests/test_rc11.py)',()=>{
 assert.ok(close(TRACK_LENGTH,4*34+2*Math.PI*21,1e-9));
 for(const [k,x,z] of [[0,10,64.5],[4,52.664,95.126],[8,-10,106.5],[12,-52.664,75.874]]){const p=trackPoint(gateS(k));assert.ok(close(p.x,x)&&close(p.z,z),`gate ${k}: ${p.x},${p.z}`);}
 assert.deepEqual(gridSlot(0).map(v=>Math.round(v*1000)/1000),[7.8,59.1]);
 assert.deepEqual(gridSlot(97).map(v=>Math.round(v*1000)/1000),[-26,69.9]);
 assert.deepEqual(boostPads().map(p=>p.map(v=>Math.round(v*1000)/1000)),[[-18,61.9],[-6,67.1],[17.973,103.9],[5.973,109.1]]);
 assert.deepEqual([0,.4,.8,1.2,1.6,2.4].map(h=>Math.round(tossPower(h)*1e6)/1e6),[0,.5,1,.5,0,1]);
 assert.equal(tossDistance(0),8);assert.equal(tossDistance(1),42);assert.ok(close(tossDistance(1,true),47.04,1e-9));
 assert.equal(FIR_PILES.length,3);assert.deepEqual(SANTA.slice(0,2),[10,55.8]);
});

test('track coordinates round-trip, the track is free and the gates need the right order',()=>{
 for(let i=0;i<300;i++){const s=i*TRACK_LENGTH/300+.21;for(const d of [-6.4,0,6.4]){const [x,z]=trackOffset(s,d),c=trackCoords(x,z),ds=((c.s-s)%TRACK_LENGTH+TRACK_LENGTH*1.5)%TRACK_LENGTH-TRACK_LENGTH/2;
  assert.ok(Math.abs(ds)<1e-6&&close(c.d,d,1e-6),`s=${s} d=${d}`);assert.ok(onTrack(x,z));assert.equal(blocked(x,z),false);assert.ok(z<BOUNDS[3]-1&&x>BOUNDS[0]+1&&x<BOUNDS[1]-1);}}
 for(let k=0;k<GATES;k++){const p=trackPoint(gateS(k));assert.ok(gateHit(k,p.x,p.z));assert.ok(!gateHit(k,p.x-p.tx*4,p.z-p.tz*4));assert.ok(!gateHit((k+1)%GATES,p.x,p.z));}
 // Race order: a finished sleigh beats any unfinished one, more gates beat fewer.
 const [x0,z0]=trackOffset(gateS(1)-3,0),[x1,z1]=trackOffset(gateS(1)-8,0);
 assert.ok(raceKey(0,0,x0,z0)>raceKey(0,0,x1,z1));assert.ok(raceKey(1,0,x1,z1)>raceKey(0,0,x0,z0));assert.ok(raceKey(5,2,0,0)>raceKey(127,0,x0,z0));assert.ok(raceKey(5,1,0,0)>raceKey(5,2,0,0));
});

test('the world contains the Nordwiese, the fence moved north and everything stays finite',()=>{
 const w=world().a;assert.ok(w.every(Number.isFinite));
 let north=0,fence=0;for(let i=0;i<w.length;i+=9){if(w[i+2]>60&&w[i+2]<112&&Math.abs(w[i])<60)north++;if(Math.abs(w[i+2]-(BOUNDS[3]+.7))<.2&&w[i+1]>.5&&w[i+1]<.8)fence++;}
 assert.ok(north>3*15000,'track, gates and toss field are missing');assert.ok(fence>0,'no fence along the new northern edge');
 // The fir piles are stations next to their props, inside the track's infield.
 for(const k of ['firpile1','firpile2','firpile3']){const [x,z]=STATIONS[k];assert.ok(!onTrack(x,z)&&trackCoords(x,z).d>HALF_WIDTH);}
});

test('Santa, reindeer, sleighs and the fir are finite part models posed by matrices',()=>{
 const parts=new Map([...santaMeshes(),...reindeerMeshes(),...sleighMeshes(),...firMeshes()]);
 for(const key of ['santa:body','santa:head','santa:arm','santa:flag','santa:shadow','deer:body','deer:head','deer:leg','deer:nose','deer:rudolph','sleigh:body','sleigh:big','sleigh:far','sleigh:shadow','fir:tree'])assert.ok(parts.get(key)?.a.length>0,key);
 for(const [key,g] of parts){assert.ok(g.a.every(Number.isFinite),key);assert.equal(g.a.length%27,0,key);}
 // Racing sleigh seat at bench height, so the seated elf pose fits it.
 const seat=parts.get('sleigh:body').a;let top=0;assert.ok(-SEAT_BACK>-.66&&-SEAT_BACK<.36,'the elf sits on the cushion');for(let i=0;i<seat.length;i+=9)if(Math.abs(seat[i])<.55&&seat[i+2]>-.7&&seat[i+2]<.4&&seat[i+1]<.9)top=Math.max(top,seat[i+1]);assert.ok(top>.74&&top<.82,`seat top ${top}`);
 const used=new Map(),add=(k,m)=>{assert.ok(parts.has(k),k);assert.equal(m.length,16);assert.ok(m.every(Number.isFinite),k);used.set(k,(used.get(k)||0)+1);};
 for(const pose of ['wave','flag','judge'])santaParts({x:SANTA[0],z:SANTA[1],a:SANTA[2],pose,go:true},1.3,add);
 sleighTeamParts(0,0,64.5,Math.PI/2,2,14,add);sleighTeamParts(19.5,0,55.4,Math.PI/2,2,0,add,{big:true});
 assert.equal(used.get('deer:rudolph'),1);assert.equal(used.get('deer:body'),7);assert.equal(used.get('deer:leg'),28);assert.equal(used.get('santa:flag'),1);
 reindeerParts(0,10,0,1,3,.8,add,{flying:true});
 const m=new Mesh();bakePart(m,parts.get('fir:tree'),firCarry({x:1,y:0,z:2,a:.5,charge:.7}));assert.ok(m.a.length===parts.get('fir:tree').a.length&&m.a.every(Number.isFinite));
});

test('Santa flies low over the plaza when the gift rain lands',()=>{
 const f=santaFlight(SANTA_DROP_AGE);assert.ok(Math.hypot(f.x,f.z-4)<1e-9&&close(f.y,16,1e-9));
 const a=santaFlight(0),b=santaFlight(SANTA_FLIGHT_SECONDS);assert.ok(Math.hypot(a.x,a.z)>100&&Math.hypot(b.x,b.z)>120,'starts and ends outside the village');
 assert.ok(a.pitch>0&&b.pitch<0,'nose down while descending, up while climbing');
 for(let t=0;t<=SANTA_FLIGHT_SECONDS;t+=.5){const p=santaFlight(t);assert.ok(p.y>=16&&[p.x,p.y,p.z,p.a,p.pitch].every(Number.isFinite));flyingSantaParts(p,t,(k,m)=>assert.ok(m.every(Number.isFinite)));}
});

test('a thrown fir arcs from the hand and then lies in the snow at the landing point',()=>{
 const q=[1,'a',-32,85,5,85,0,1.7,37,0],start=tossFlight(q);assert.ok(close(start.x,-32)&&close(start.y,1.4)&&!start.landed);
 const mid=tossFlight([...q.slice(0,6),.85,1.7]);assert.ok(mid.y>5,'a high arc');
 const end=tossFlight([...q.slice(0,6),9,1.7]);assert.ok(close(end.x,5)&&close(end.z,85)&&close(end.y,.45)&&close(end.pitch,Math.PI/2)&&end.landed);
 assert.ok(close(start.a,Math.PI/2),'flies towards +x');
});

test('sleigh prediction follows server.py: frozen before the start, grip, deep snow and turbo',()=>{
 const input={x:1,z:0,a:Math.PI/2,run:false},on={x:-20,z:64.5},off={x:-20,z:85.5};
 const p={...on,slideX:5,slideZ:0};sleighVelocity(p,input,.05,1,{go:false,boost:false});assert.deepEqual([p.slideX,p.slideZ],[0,0]);
 const run=(start,opts,steps=60)=>{const q={...start,slideX:0,slideZ:0};for(let i=0;i<steps;i++)sleighVelocity(q,input,.05,1,opts);return q.slideX;};
 const v=run(on,{go:true,boost:false});assert.ok(v>TRACK.speed*.9&&v<TRACK.speed,'grip approaches the cruise speed');
 assert.ok(close(run(off,{go:true,boost:false}),v*TRACK.offtrack,1e-6));
 assert.ok(close(run(on,{go:true,boost:true}),v*TRACK.boost,1e-6));
 // The full predict() uses it when a sleigh is given; positions advance along +x.
 const me={x:-20,z:64.5,y:0,a:0,tx:-20,tz:64.5,ty:0,received:0,slideX:0,slideZ:0};
 for(let i=0;i<20;i++)predict(me,input,.05,0,0,1,false,{go:true,boost:false});assert.ok(me.x>-20&&close(me.z,64.5,1e-6));
});

test('new sounds stay short and the HUD keeps its key list',()=>{
 for(const k of ['jingle','boost','toss','thud','finish']){assert.ok(SFX_PRESETS[k]?.length>0,k);for(const [,,,d,,delay] of SFX_PRESETS[k])assert.ok(d<=.5&&delay+d<1,k);}
 const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
 assert.match(html,/id="powerMeter"/);assert.equal((html.match(/<kbd>/g)||[]).length,19);
});
