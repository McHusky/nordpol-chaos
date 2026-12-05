// rc.18 graphics: windows no longer glow through walls, their light falls on wall and snow,
// the old window trim is gone from closed houses and the mountain caps no longer flicker.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {world} from '../public/engine.js';
import {WORLD} from '../public/world-layout.js';
import {GLOW_COLORS,PANE_COLORS,splitByColors,glowOccluders,windowLight,WINDOW_LIGHT} from '../public/atmosphere.js';
import {houseWindows,wallFrame} from '../public/village.js';
import {winterDetails} from '../public/visuals.js';

const closed=WORLD.buildings.filter(b=>!b[7]);
const hex=c=>'#'+c.map(v=>Math.round(v*255).toString(16).padStart(2,'0')).join('');
const verts=m=>{const out=[];for(let i=0;i<m.a.length;i+=9)out.push({p:m.a.slice(i,i+3),c:m.a.slice(i+6,i+9)});return out;};
const windows=closed.flatMap(([key,x,z,w,d,h])=>houseWindows(x,z,w,d).map(win=>({key,house:[x,z,w,d,h],win})));
// Window-local coordinates (u along the wall, v up, w out of the wall) of a world point.
const local=([wx,wy,wz,alongX,out],[x,y,z])=>alongX?[(x-wx)*out,y-wy,(z-wz)*out]:[-(z-wz)*out,y-wy,(x-wx)*out];

test('every closed house has six lit windows on its four walls',()=>{
 assert.equal(windows.length,36);
 for(const {house:[x,z,w,d],win:[wx,wy,wz,alongX,out]} of windows){
  assert.equal(wy,2.5);
  if(alongX){assert.equal(wz,z+out*d/2);assert.ok(Math.abs(wx-x)+1.1<w/2);}
  else{assert.equal(wx,x+out*w/2);assert.equal(wz,z);}
  const {P}=wallFrame(wx,wy,wz,alongX,out);assert.deepEqual(local([wx,wy,wz,alongX,out],P(.4,.3,.2)).map(v=>+v.toFixed(6)),[.4,.3,.2]);
 }
});

test('window panes and backlit curtains appear only inside the lit windows',()=>{
 const set=new Set(PANE_COLORS);assert.equal(set.size,PANE_COLORS.length);
 for(const c of PANE_COLORS)assert.ok(GLOW_COLORS.includes(c),c);
 const {glow}=splitByColors(world(),PANE_COLORS);let n=0;
 for(const {p} of verts(glow)){n++;
  assert.ok(windows.some(({win})=>{const [u,v,w]=local(win,p);return Math.abs(u)<1.0&&Math.abs(v)<1.0&&w>.04&&w<.1;}),`stray window colour at ${p.map(v=>v.toFixed(2))}`);}
 assert.ok(n>=windows.length*12,`only ${n} window vertices`);
});

test('the glow occluders fill every closed house without poking out of its walls',()=>{
 const occ=verts(glowOccluders());assert.ok(occ.every(({c})=>c.every(v=>v===0)),'occluders must be black');
 for(const [key,x,z,w,d,h] of closed){
  const mine=occ.filter(({p})=>Math.abs(p[0]-x)<w/2+.01&&Math.abs(p[2]-z)<d/2+.01);assert.ok(mine.length>=36,key);
  for(const {p} of mine){assert.ok(Math.abs(p[0]-x)<=w/2-.04&&Math.abs(p[2]-z)<=d/2-.04,`${key} occluder outside the wall`);assert.ok(p[1]>0&&p[1]<h+h*.52,key);}
  // The box reaches the windows: the room behind every pane is closed.
  const ys=mine.map(({p})=>p[1]);assert.ok(Math.min(...ys)<1.5&&Math.max(...ys)>3.5,key);
 }
});

test('window light stays on its own wall and fades to nothing',()=>{
 const {wall,ground}=windowLight();
 const w=verts(wall),g=verts(ground);assert.ok(w.length>=windows.length*48&&g.length>=windows.length*14*5);
 const max=Math.max(...WINDOW_LIGHT);
 for(const {p,c} of [...w,...g])for(const [k,v] of c.entries()){assert.ok(v>=0&&v<=WINDOW_LIGHT[k]+1e-9);assert.ok(v<=max);}
 assert.ok(w.some(({c})=>c.every(v=>v===0))&&g.some(({c})=>c.every(v=>v===0)),'outer edge must be black');
 for(const {p} of w){
  const home=closed.find(([,x,z,ww,d])=>Math.abs(p[0]-x)<=ww/2+.2&&Math.abs(p[2]-z)<=d/2+.2);assert.ok(home,`wall light off any house at ${p}`);
  const [key,x,z,ww,d,h]=home;assert.ok(Math.abs(p[0]-x)<=ww/2+.13&&Math.abs(p[2]-z)<=d/2+.13,key);
  assert.ok(p[1]>=.74&&p[1]<=h-.09,`${key} light below the plinth or above the eaves (${p[1]})`);
 }
 for(const {p} of g){assert.equal(p[1],.1);assert.ok(!closed.some(([,x,z,ww,d])=>Math.abs(p[0]-x)<ww/2&&Math.abs(p[2]-z)<d/2),'pool inside a house');}
});

test('closed houses keep only their own window dressing (no old trim in the openings)',()=>{
 const {wood,snow,lights}=winterDetails();
 for(const [name,m] of Object.entries({wood,snow,lights}))for(const {p} of verts(m))for(const {key,win} of windows){
  const [u,v,w]=local(win,p);assert.ok(!(Math.abs(u)<1.5&&Math.abs(v)<1.25&&w>-.05&&w<.6),`${name} piece in front of a ${key} window`);}
});

test('mountain snow caps never lie in the plane of their rock (no flickering stripes)',()=>{
 const planes=new Map(),m=world();
 for(let i=0;i<m.a.length;i+=27){
  const c=hex(m.a.slice(i+6,i+9));if(c!=='#8aacc5'&&c!=='#e4f0f8')continue;
  const a=m.a.slice(i,i+3),b=m.a.slice(i+9,i+12),e=m.a.slice(i+18,i+21);
  const u=b.map((v,k)=>v-a[k]),v=e.map((v,k)=>v-a[k]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...n);if(l<1e-9)continue;
  const nn=n.map(x=>x/l),key=[...nn.map(x=>x.toFixed(3)),(nn[0]*a[0]+nn[1]*a[1]+nn[2]*a[2]).toFixed(2)].join();
  const seen=planes.get(key)||new Set();seen.add(c);planes.set(key,seen);
 }
 const shared=[...planes.values()].filter(s=>s.size>1).length;assert.equal(shared,0,`${shared} cap faces share a plane with rock`);
});

test('Babylon keeps the window panes out of the bloom and adds the window light at night',()=>{
 const src=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
 assert.match(src,/splitByColors\(glow,PANE_COLORS\)/);
 assert.match(src,/this\.mesh\('village-windows',panes\)/);
 assert.doesNotMatch(src,/addIncludedOnlyMesh\(wp\)/);
 assert.match(src,/occluded\.a=occluded\.a\.concat\(/);
 assert.match(src,/windowLight\(\)/);
 assert.match(src,/m\.isVisible=p\.halo>\.02/);
});
