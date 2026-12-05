// rc.17 village: half-timbered houses with snowy shingle roofs, signs, wreaths and garlands.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Mesh,worldRoofs} from '../public/engine.js';
import {WORLD} from '../public/world-layout.js';
import {GLOW_COLORS,splitByColors} from '../public/atmosphere.js';
import {mix,hash,house,openRoof,openFacade,shingleRoof,wreath,icon,hangingSign} from '../public/village.js';
// rc.18: the houses are the closed ones and the two walkable rooms (flag 'room'); the workshops
// (flag true) are the open buildings.
const closed=WORLD.buildings.filter(b=>b[7]!==true),open=WORLD.buildings.filter(b=>b[7]===true);
const build=b=>{const [key,x,z,w,d,h,c,flag]=b,m=new Mesh();house(m,x,z,w,d,h,c,'#9a4a45',key,flag==='room');return m;};
test('helpers are deterministic',()=>{
 assert.equal(mix('#000000','#ffffff',.5),'#808080');assert.equal(mix('#a04f4e','#a04f4e',.3),'#a04f4e');
 for(let i=0;i<50;i++){const v=hash(i*.7,i);assert.ok(v>=0&&v<1);assert.equal(v,hash(i*.7,i));}
});
test('every house is finite, deterministic and bounded',()=>{
 assert.equal(closed.length,6);
 for(const b of closed){const a=build(b).a,c=build(b).a;assert.deepEqual(a,c);assert.ok(a.every(Number.isFinite));
  const tris=a.length/27;assert.ok(tris>2000&&tris<5000,`${b[0]} ${tris}`);}
});
test('below head height nothing sticks out further than an elf keeps away from a wall',()=>{
 // Collision is the wall footprint with a 0.45 m margin: window boxes, the plinth, the door and
 // the wreath stay inside it, so no elf ever walks through something solid-looking.
 for(const b of closed){const [key,x,z,w,d]=b,a=build(b).a;let low=0,high=0;
  for(let i=0;i<a.length;i+=9){const o=Math.max(Math.abs(a[i]-x)-w/2,Math.abs(a[i+2]-z)-d/2);if(a[i+1]<2.6)low=Math.max(low,o);else high=Math.max(high,o);}
  assert.ok(low<.45,`${key} ${low}`);assert.ok(high<1.6,`${key} ${high}`);}
});
test('lit windows and bulbs still glow, the rest of the house does not',()=>{
 for(const b of closed){const {glow,rest}=splitByColors(build(b),GLOW_COLORS);assert.ok(glow.a.length/27>=300,b[0]);assert.ok(rest.a.length>glow.a.length*4,b[0]);}
});
test('shingle roofs carry snow on top and icicles at the eaves',()=>{
 const m=new Mesh();shingleRoof(m,0,4,0,10,8,2.4,'#9a4a45',1);assert.ok(m.a.every(Number.isFinite));
 let top=-1,snowTop=-1,low=99;for(let i=0;i<m.a.length;i+=9){const y=m.a[i+1];top=Math.max(top,y);low=Math.min(low,y);
  const white=m.a[i+6]>.85&&m.a[i+7]>.9&&m.a[i+8]>.9;if(white)snowTop=Math.max(snowTop,y);}
 assert.ok(top>=4+2.4);assert.ok(snowTop>=top-.05,'the highest thing on the roof is snow');assert.ok(low<4,'icicles hang below the eaves');
});
test('signs, icons and wreaths are finite',()=>{
 for(const kind of ['cookie','gift','mug','bell','fir','star','gear','teddy','heart']){const m=new Mesh();icon(m,kind,0,3,0,1);assert.ok(m.a.length>0,kind);assert.ok(m.a.every(Number.isFinite),kind);
  const s=new Mesh();hangingSign(s,0,1,3.75,0,kind);assert.ok(s.a.length>m.a.length,kind);assert.ok(s.a.every(Number.isFinite),kind);}
 const w=new Mesh();wreath(w,0,2,0);assert.ok(w.a.length>0&&w.a.every(Number.isFinite));
});
test('workshop and bakery get shingled roofs and dressed facades',()=>{
 // rc.18: plus the roofs of the two walkable rooms (hidden while someone is inside).
 assert.equal(open.length,2);const roofs=worldRoofs();assert.equal(roofs.length,4);assert.deepEqual(roofs.map(([b])=>b[7]),[true,true,'room','room']);
 for(const [b,g] of roofs){assert.ok(g.a.every(Number.isFinite));assert.ok(g.a.length/27>(b[7]===true?1500:1000));}
 for(const b of open){const r=new Mesh(),f=new Mesh();openRoof(r,b);openFacade(f,b);assert.ok(r.a.every(Number.isFinite)&&f.a.every(Number.isFinite));assert.ok(f.a.length>0);}
});
