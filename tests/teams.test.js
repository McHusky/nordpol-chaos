// rc.9: teams in the client and the roaming Krampus model.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {TEAMS,TEAM_MODES,teamOf,teamBadge,teamStandings,teamRoundLines,teamRing} from '../public/teams.js';
import {krampusMeshes,krampusRoamParts,ROAM_RISE} from '../public/krampus.js';
import {Mesh} from '../public/engine.js';

const read=path=>readFileSync(new URL(path,import.meta.url),'utf8');

test('client teams and host options match the server',()=>{
 const server=read('../server.py');
 const pairs=[...server.match(/^TEAMS=\((.*)\)$/m)[1].matchAll(/\('(\w+)','([^']+)'\)/g)].map(m=>[m[1],m[2]]);
 assert.deepEqual(pairs,Object.entries(TEAMS).map(([k,v])=>[k,v.name]));
 const modes=[...server.match(/^TEAM_MODES=\((.*)\)$/m)[1].matchAll(/'(\w+)'/g)].map(m=>m[1]);
 assert.deepEqual(TEAM_MODES.map(m=>m[0]),modes);
 const html=read('../public/index.html');
 const options=[...html.match(/<select id="hostTeams">(.*?)<\/select>/)[1].matchAll(/value="(\w+)"/g)].map(m=>m[1]);
 assert.deepEqual(options,modes);
 for(const t of Object.values(TEAMS))assert.match(t.color,/^#[0-9a-f]{6}$/);
 assert.equal(new Set(Object.values(TEAMS).map(t=>t.badge)).size,4);
});
test('standings rank ties together and ignore unknown teams',()=>{
 const rows=teamStandings([['blue',500,3],['red',900,4],['gold',500,3],['evil',9999,1],'x']);
 assert.deepEqual(rows.map(r=>[r.key,r.rank]),[['red',1],['blue',2],['gold',2]]);
 assert.equal(teamOf('toString'),null);assert.equal(teamBadge('nope'),'');
 assert.deepEqual(teamRoundLines([['green',612,25],['red',0,0]]),['🟢 Grüne Tannen +612 · 25 Wichtel','🔴 Rote Zipfel +0']);
});
test('team ring is a flat finite ring under the feet',()=>{
 const g=new Mesh();teamRing(g,TEAMS.gold.color);assert.ok(g.a.length>0&&g.a.length%9===0);
 for(let i=0;i<g.a.length;i+=9){const [x,y,z]=[g.a[i],g.a[i+1],g.a[i+2]];assert.ok([x,y,z].every(Number.isFinite));assert.ok(y>=0&&y<.1);assert.ok(Math.hypot(x,z)<.9);}
});
test('roaming Krampus poses stay finite and use only his own meshes',()=>{
 const keys=new Set(krampusMeshes().keys());
 for(const k of [{x:3,z:-2,a:1,age:0,speed:0},{x:0,z:0,a:4,age:ROAM_RISE/2,speed:6.8},{x:10,z:5,a:-2,age:9,speed:9.5,sink:.5},{x:1,z:1,a:0,age:3,speed:NaN,sink:2}]){
  const seen=[];krampusRoamParts(k,12.3,(key,m)=>{seen.push(key);assert.ok(keys.has(key),key);assert.ok(Array.from(m).every(Number.isFinite),key);});
  for(const part of ['krampus:shadow','krampus:body','krampus:head','krampus:rod'])assert.ok(seen.includes(part),part);
 }
});
test('the game wires teams, the Krampus switch and the roaming model',()=>{
 const game=read('../public/game.js');
 assert.match(game,/send\(\{t:'prefs',scareOff:social\.scareOff\}\)/,'the personal switch reaches the server on join');
 assert.match(game,/\$\('scareOff'\)\.addEventListener\('change'/,'and whenever it changes');
 assert.match(game,/renderer\.roam\?\.\(roam\)/);
 assert.match(game,/send\(\{t:'teams',value:\$\('hostTeams'\)\.value\}\)/);
 const renderer=read('../public/babylon-renderer.js');
 assert.match(renderer,/krampusRoamParts\(this\.roaming/);assert.match(renderer,/this\.add\('team:'\+p\.team/);
});
