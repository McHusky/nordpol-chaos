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
