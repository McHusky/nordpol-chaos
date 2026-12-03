// rc.8: Christmas market stalls (client table, reach, prediction speed, wares).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {STALLS,TREATS,STALL_TREATS,STALL_REACH,COCOA_SPEED,nearestStall,stallDistance,buffSpeed} from '../public/market.js';
import {WORLD} from '../public/world-layout.js';
import {blocked} from '../public/motion.js';
import {stallWares} from '../public/visuals.js';
import {Mesh} from '../public/engine.js';

test('every stall prop gets a known treat in layout order',()=>{
 const props=WORLD.props.filter(p=>p[6]==='stall');
 assert.equal(STALLS.length,props.length);assert.equal(STALLS.length,6);
 STALLS.forEach(([i,x,z,w,d,treat],n)=>{assert.equal(i,n);assert.deepEqual([x,z,w,d],props[n].slice(0,4));assert.ok(TREATS[treat],treat);});
 assert.deepEqual(new Set(STALL_TREATS),new Set(Object.keys(TREATS)));
});
test('each stall can be reached from a walkable spot in front of it',()=>{
 for(const s of STALLS){const [,x,z,,d]=s;const spot=[x,z+d/2+.8];
  assert.equal(blocked(...spot),false,`stall ${s[0]} front is walkable`);
  assert.ok(stallDistance(s,...spot)<=STALL_REACH);assert.equal(nearestStall(...spot)?.[0],s[0]);}
 assert.equal(nearestStall(0,0),null);
});
test('prediction speed matches the server cocoa buff only while active',()=>{
 assert.equal(buffSpeed('cocoa',3),COCOA_SPEED);assert.equal(buffSpeed('cocoa',0),1);
 assert.equal(buffSpeed('gingerbread',5),1);assert.equal(buffSpeed('',5),1);
});
test('stall wares produce finite geometry for every treat',()=>{
 for(const treat of Object.keys(TREATS)){const wood=new Mesh(),lights=new Mesh();stallWares(wood,lights,0,0,3.2,1.8,treat);
  assert.ok(wood.a.length>0&&wood.a.length%9===0,treat);
  assert.ok([...wood.a,...lights.a].every(Number.isFinite),`${treat} has only finite vertices`);
  // Wares stay on or under the stall roof (awning at y≈3.1) and within its footprint.
  for(let i=0;i<wood.a.length;i+=9){assert.ok(wood.a[i+1]>=1.2&&wood.a[i+1]<=3.1,`${treat} height`);assert.ok(Math.abs(wood.a[i])<=1.8&&Math.abs(wood.a[i+2])<=1.3,`${treat} footprint`);}}
});
