// rc.8: breath clouds in front of the elves' faces.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {breathPuffs,BREATH_PERIOD,BREATH_RANGE} from '../public/atmosphere.js';

const elf=(id,x,z,a=0,extra={})=>({id,x,z,y:0,a,...extra});

test('every nearby elf exhales in front of its face, staggered in time',()=>{
 const p=elf('abc',0,0,0);let seen=0;
 for(let t=0;t<BREATH_PERIOD;t+=.05){const puffs=breathPuffs([p],t,[0,5,-6]);
  for(const b of puffs){seen++;assert.ok(b.z>.4&&b.z<1.3&&Math.abs(b.x)<1e-9,'in front of the face');assert.ok(b.y>1.3&&b.y<1.8);assert.ok(b.scale>0&&b.scale<1.3);}}
 assert.ok(seen>10,'puffs appear during each breath');
 const a=elf('a',0,0),b=elf('zz-other',0,0);const times=t=>[breathPuffs([a],t,[0,0,0]).length>0,breathPuffs([b],t,[0,0,0]).length>0];
 let differs=false;for(let t=0;t<BREATH_PERIOD;t+=.1){const [x,y]=times(t);if(x!==y)differs=true;}
 assert.ok(differs,'not all elves breathe in sync');
});
test('far, knocked-out or seated elves do not breathe and the limit holds',()=>{
 const t=0;const far=elf('f',BREATH_RANGE+1,0),knocked=elf('k',0,0,0,{knock:.5}),seated=elf('s',0,0,0,{seat:'1:0'});
 for(let tt=0;tt<BREATH_PERIOD;tt+=.1)assert.equal(breathPuffs([far,knocked,seated],t+tt,[0,0,0]).length,0);
 const crowd=Array.from({length:80},(_,i)=>elf('e'+i,i%9,Math.floor(i/9)));
 for(let tt=0;tt<BREATH_PERIOD;tt+=.2)assert.ok(breathPuffs(crowd,tt,[0,0,0],30).length<=30);
});
test('running elves breathe faster and puffs stay finite',()=>{
 const count=p=>{let n=0,was=false;for(let t=0;t<12;t+=.02){const on=breathPuffs([p],t,[0,0,0]).length>0;if(on&&!was)n++;was=on;}return n;};
 assert.ok(count(elf('r',0,0,1,{running:true,moving:true}))>count(elf('r',0,0,1)));
 for(const b of breathPuffs([elf('n',NaN,0)],0,[0,0,0]))assert.ok(Number.isFinite(b.x));
});
