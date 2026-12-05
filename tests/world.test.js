import {test} from 'node:test';
import assert from 'node:assert/strict';
import {world,STATIONS} from '../public/engine.js';
import {OBSTACLES} from '../public/motion.js';
test('world geometry is finite, deterministic and within the static vertex budget',()=>{
 const a=world().a,b=world().a;assert.ok(a.length/9<350000);assert.equal(a.length,b.length);assert.ok(a.every(Number.isFinite));assert.deepEqual(a.slice(0,200),b.slice(0,200));
});
test('quiz stations accessible and not overlapping',()=>{
 for(const name of ['answerA','answerB','answerC']){const [x,z,r]=STATIONS[name];assert.ok(!OBSTACLES.some(([ox,oz,hx,hz])=>Math.abs(x-ox)<hx+r&&Math.abs(z-oz)<hz+r));}
 assert.ok(STATIONS.answerB[0]-STATIONS.answerA[0]>STATIONS.answerA[2]+STATIONS.answerB[2]);
});
import {WORLD,BOUNDS} from '../public/world-layout.js';
import {move,blocked,clearLine} from '../public/motion.js';
import {readFileSync} from 'node:fs';
import {worldRoofs} from '../public/engine.js';
test('world data matches Python and is more than twice the playable area',()=>{
 assert.deepEqual(WORLD,JSON.parse(readFileSync(new URL('../public/world-layout.json',import.meta.url),'utf8')));
 assert.ok((BOUNDS[1]-BOUNDS[0])*(BOUNDS[3]-BOUNDS[2])>2*86*67);
 // rc.18: two workshop roofs and the roofs of the two walkable rooms.
 assert.equal(worldRoofs().length,4);for(const [,g] of worldRoofs())assert.ok(g.a.every(Number.isFinite));
});
test('doors are open; solid walls and belts block even long swept movement',()=>{
 for(const x of [-34,34]){assert.deepEqual(move(x,-10,0,-8),[x,-18]);assert.deepEqual(move(x+6,-10,0,-8),[x+6,-10]);assert.deepEqual(move(x-14,-25,4,0),[x-14,-25]);}
 assert.equal(blocked(34,-29),true);assert.equal(clearLine(34,-27,34,-31),false);assert.deepEqual(move(34,-27,0,-4),[34,-27]);
});
