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
test('client prediction lets feet above a bench pass and land, but not through walls',async()=>{
 const {blocked,move,groundHeight,OBSTACLE_TOPS,solid}=await import('../public/motion.js');
 // rc.18: six benches outdoors, two in the café and two facing the fireplace in the Wichtelstube.
 const finite=OBSTACLE_TOPS.filter(Number.isFinite);assert.equal(finite.filter(t=>t===.8).length,10);assert.equal(finite.filter(t=>t===1.25).length,7);
 // rc.12: plus the three steps of the award podium (as easy to climb as a bench).
 assert.deepEqual(finite.filter(t=>t!==.8&&t!==1.25).sort(),[.45,.65,.9]);assert.equal(finite.length,20);
 // Bench at (-10, 11), 2.2 x 0.9.
 assert.equal(blocked(-10,11.2),true);assert.equal(blocked(-10,11.2,.45,.8),false);assert.equal(blocked(-10,11.2,.45,.5),true);
 assert.equal(groundHeight(-10,11.2,.9),.8);assert.equal(groundHeight(-10,11.2,.5),0);assert.equal(groundHeight(-10,14,.9),0);
 assert.deepEqual(move(-10,9.8,0,1,0),[-10,9.8]);assert.deepEqual(move(-10,9.8,0,1,.85),[-10,10.8]);
 // Fence top needs clearance; walls never become passable.
 assert.equal(blocked(-7,-28,.45,1.15),true);assert.equal(blocked(-7,-28,.45,1.3),false);
 assert.equal(solid(99).length,OBSTACLE_TOPS.length-20);
});
test('golden bells: count, reach and finite posts',async()=>{
 const {BELLS,BELL_REACH,bellCount,nearestBell,bellInReach}=await import('../public/market.js');
 const {bellPost}=await import('../public/visuals.js');
 assert.equal(BELLS.length,8);assert.equal(bellCount(0),0);assert.equal(bellCount(255),8);assert.equal(bellCount(0b1010),2);
 BELLS.forEach(([x,z,y],i)=>{
  const spot=[[1.1,0],[-1.1,0],[0,1.1],[0,-1.1]].map(([dx,dz])=>[x+dx,z+dz]).find(([sx,sz])=>!blocked(sx,sz));
  assert.ok(spot,`bell ${i} has a walkable spot`);assert.equal(nearestBell(...spot),i);
  assert.equal(bellInReach(i,0),y<2,'only the high bell needs a jump');assert.ok(bellInReach(i,.8));
  const wood=new Mesh(),lights=new Mesh();bellPost(wood,lights,x,z,y);assert.ok([...wood.a,...lights.a].every(Number.isFinite));
 });
 assert.equal(nearestBell(0,0),-1);assert.ok(BELL_REACH>=1.2);
});
