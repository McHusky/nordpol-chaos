// rc.18 graphics: windows no longer glow through walls, their light falls on wall and snow,
// the old window trim is gone from closed houses and the mountain caps no longer flicker.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {world} from '../public/engine.js';
import {WORLD} from '../public/world-layout.js';
import {GLOW_COLORS,PANE_COLORS,splitByColors,glowOccluders,windowLight,litWindows,WINDOW_LIGHT} from '../public/atmosphere.js';
import {houseWindows,openWindows,wallFrame} from '../public/village.js';
import {winterDetails} from '../public/visuals.js';

// Houses: the closed ones and the two walkable rooms (flag 'room'); open: the two workshops.
const closed=WORLD.buildings.filter(b=>b[7]!==true),solidHouses=WORLD.buildings.filter(b=>b[7]===false),open=WORLD.buildings.filter(b=>b[7]===true);
const hex=c=>'#'+c.map(v=>Math.round(v*255).toString(16).padStart(2,'0')).join('');
const verts=m=>{const out=[];for(let i=0;i<m.a.length;i+=9)out.push({p:m.a.slice(i,i+3),c:m.a.slice(i+6,i+9)});return out;};
const windows=closed.flatMap(([key,x,z,w,d,h])=>houseWindows(x,z,w,d).map(win=>({key,house:[x,z,w,d,h],win,W:.925,H:.95})));
const shops=open.flatMap(b=>openWindows(b).map(([x,y,z,alongX,out,W,H])=>({key:b[0],win:[x,y,z,alongX,out],W,H})));
// Inside a walkable room every window also shows on the inner face of its 0.4 m wall.
const inner=WORLD.buildings.filter(b=>b[7]==='room').flatMap(([key,x,z,w,d])=>houseWindows(x,z,w,d).map(([wx,wy,wz,alongX,out])=>({key,win:[alongX?wx:wx-out*.4,wy,alongX?wz-out*.4:wz,alongX,-out],W:.925,H:.95})));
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
  assert.ok([...windows,...shops,...inner].some(({win,W,H})=>{const [u,v,w]=local(win,p);return Math.abs(u)<=W+1e-6&&Math.abs(v)<=H+1e-6&&w>.04&&w<.1;}),`stray window colour at ${p.map(v=>v.toFixed(2))}`);}
 assert.ok(n>=windows.length*12+shops.length*12+inner.length*12,`only ${n} window vertices`);assert.equal(inner.length,12);
});

test('the glow occluders fill every closed house without poking out of its walls',()=>{
 const occ=verts(glowOccluders());assert.ok(occ.every(({c})=>c.every(v=>v===0)),'occluders must be black');
 for(const [key,x,z,w,d,h] of solidHouses){
  const mine=occ.filter(({p})=>Math.abs(p[0]-x)<w/2+.01&&Math.abs(p[2]-z)<d/2+.01);assert.ok(mine.length>=36,key);
  for(const {p} of mine){assert.ok(Math.abs(p[0]-x)<=w/2-.04&&Math.abs(p[2]-z)<=d/2-.04,`${key} occluder outside the wall`);assert.ok(p[1]>0&&p[1]<h+h*.52,key);}
  // The box reaches the windows: the room behind every pane is closed.
  const ys=mine.map(({p})=>p[1]);assert.ok(Math.min(...ys)<1.5&&Math.max(...ys)>3.5,key);
 }
});

test('bakery and factory show real panes: six outside, fifteen inside each',()=>{
 for(const b of open){const list=openWindows(b),[,x,z,w,d]=b;assert.equal(list.length,21);
  const outside=list.filter(([wx,,wz,alongX])=>alongX&&wz>z);assert.equal(outside.length,6);
  for(const [wx,,wz] of outside){assert.equal(wz,z+d/2+.3);assert.ok(Math.abs(wx-x)>3.9&&Math.abs(wx-x)<w/2-1,'clear of door and corner');}
  for(const [wx,,wz,alongX,out] of list.filter(w=>!outside.includes(w)))assert.ok(alongX?wz<z&&out===1:Math.sign(x-wx)===out,'inside windows face the room');}
 // The old glowing boxes are gone from the world mesh.
 const colors=new Set();const m=world();for(let i=0;i<m.a.length;i+=9)colors.add(hex(m.a.slice(i+6,i+9)));
 for(const c of ['#ffe2a0','#ffe0a0','#ffe1a1'])assert.ok(!colors.has(c),c);
});

test('window light stays on its own wall and fades to nothing',()=>{
 const {wall,ground}=windowLight(),lit=litWindows();assert.equal(lit.length,windows.length+12);
 const w=verts(wall),g=verts(ground);assert.ok(w.length>=lit.length*48&&g.length>=lit.length*14*5);
 const max=Math.max(...WINDOW_LIGHT);
 for(const {p,c} of [...w,...g])for(const [k,v] of c.entries()){assert.ok(v>=0&&v<=WINDOW_LIGHT[k]+1e-9);assert.ok(v<=max);}
 assert.ok(w.some(({c})=>c.every(v=>v===0))&&g.some(({c})=>c.every(v=>v===0)),'outer edge must be black');
 for(const {p} of w){
  const home=WORLD.buildings.find(([,x,z,ww,d,,,f])=>Math.abs(p[0]-x)<=ww/2+.2&&Math.abs(p[2]-z)<=d/2+(f===true?.5:.2));assert.ok(home,`wall light off any house at ${p}`);
  const [key,x,z,ww,d,h,,f]=home,o=f===true;assert.ok(Math.abs(p[0]-x)<=ww/2+.13&&Math.abs(p[2]-z)<=d/2+(o?.43:.13),key);
  if(f==='room'&&p[2]>z)assert.ok(Math.abs(p[0]-x)>=1.3,`${key} light hangs in the open doorway`);
  if(o){assert.ok(Math.abs(p[0]-x)>=3.04,`${key} light on the doorway`);assert.ok(p[1]>=.29&&p[1]<=4.91,key);}
  else assert.ok(p[1]>=.74&&p[1]<=h-.09,`${key} light below the plinth or above the eaves (${p[1]})`);
 }
 for(const {p} of g){assert.equal(p[1],.1);assert.ok(!WORLD.buildings.some(([,x,z,ww,d])=>Math.abs(p[0]-x)<ww/2&&Math.abs(p[2]-z)<d/2),'pool inside a house');}
});

test('closed houses keep only their own window dressing (no old trim in the openings)',()=>{
 const {wood,snow,lights}=winterDetails();
 // No light strip runs across any window, open buildings included.
 for(const {p} of verts(lights))for(const {key,win,W,H} of [...windows,...shops]){const [u,v,w]=local(win,p);assert.ok(!(Math.abs(u)<W&&Math.abs(v)<H&&w>-.05&&w<.6),`light in front of a ${key} window`);}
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

test('lanterns have an iron frame around a small warm core',()=>{
 const m=world(),core=[],iron=[];
 for(let i=0;i<m.a.length;i+=9){const c=hex(m.a.slice(i+6,i+9)),p=m.a.slice(i,i+3);if(c==='#f9d381')core.push(p);else if(c==='#2b3442')iron.push(p);}
 for(const [x,z] of WORLD.lamps){
  const mine=core.filter(p=>Math.hypot(p[0]-x,p[2]-z)<.5);assert.ok(mine.length>=36,'core');
  for(const p of mine){assert.ok(Math.abs(p[0]-x)<=.21+1e-9&&Math.abs(p[2]-z)<=.21+1e-9,'core wider than the frame');}
  const frame=iron.filter(p=>Math.hypot(p[0]-x,p[2]-z)<.6&&p[1]>2.9&&p[1]<4);assert.ok(frame.length>=8*36,'frame');
 }
});

test('chimney smoke rises from every chimney, grows and drifts, within range only',async()=>{
 const {chimneyTops,smokePuffs,SMOKE_PUFFS,SMOKE_RANGE}=await import('../public/atmosphere.js');
 const tops=chimneyTops();assert.equal(tops.length,WORLD.buildings.length);
 for(const [i,[x,y,z]] of tops.entries()){const [,bx,bz,w,d,h]=WORLD.buildings[i];assert.ok(Math.abs(x-bx)<w/2&&Math.abs(z-bz)<d/2&&y>h+3.5&&y<h+6);}
 for(const t of [0,1.3,17.9,600.25]){
  const all=smokePuffs(t,[0,2,0],tops,500);assert.equal(all.length,tops.filter(([x,,z])=>Math.hypot(x,z)<=SMOKE_RANGE).length*SMOKE_PUFFS);
  for(const p of all){assert.ok([p.x,p.y,p.z,p.scale].every(Number.isFinite));assert.ok(p.scale>=0&&p.scale<1.7);assert.ok(tops.some(([x,y])=>p.y>=y&&p.y<=y+3.5));}
 }
 assert.ok(smokePuffs(5,[0,2,0],tops,10).length<=10);
 assert.equal(smokePuffs(5,[400,2,400],tops).length,0);
 // Puffs rise over time.
 const a=smokePuffs(10,[0,2,0],tops.slice(0,1),1)[0],b=smokePuffs(10.4,[0,2,0],tops.slice(0,1),1)[0];assert.ok(b.y>a.y);
});

test('walkable rooms: decoration and furniture are finite, deterministic and inside their walls',async()=>{
 const {ROOMS,roomKind,roomDecor,ROOM_PROPS,FIREPLACES}=await import('../public/rooms.js');
 const {Mesh}=await import('../public/engine.js');
 assert.deepEqual(ROOMS.map(b=>b[0]+':'+roomKind(b[0])),['lodgeWest:stube','lodgeEast:cafe']);
 const a=roomDecor(Mesh),b=roomDecor(Mesh);
 for(const k of ['decor','lights']){assert.deepEqual(a[k].a,b[k].a);assert.ok(a[k].a.every(Number.isFinite),k);assert.ok(a[k].a.length>0,k);}
 assert.ok(a.decor.a.length/9<30000,`room decoration ${a.decor.a.length/9} vertices`);
 for(const m of [a.decor,a.lights])for(let i=0;i<m.a.length;i+=9){const [x,y,z]=m.a.slice(i,i+3);
  const room=ROOMS.find(([,bx,bz,w,d])=>Math.abs(x-bx)<=w/2+.01&&Math.abs(z-bz)<=d/2+.01);assert.ok(room,`decoration outside the rooms at ${x},${z}`);assert.ok(y>=0&&y<=room[5],'below the eaves');}
 // Furniture kinds from make_world.py are all drawn and stay inside the room's inner walls.
 const kinds=new Set(WORLD.props.filter(p=>ROOMS.some(([,bx,bz,w,d])=>Math.abs(p[0]-bx)<w/2&&Math.abs(p[1]-bz)<d/2)).map(p=>p[6]));
 assert.deepEqual([...kinds].sort(),['bench','benchSouth','cafecounter','cafetable','fireplace','roomtree','table']);
 for(const [x,z,w,d,h,c,kind] of WORLD.props){if(!ROOM_PROPS[kind])continue;const m=new Mesh();ROOM_PROPS[kind](m,x,z,w,d,h,c);assert.ok(m.a.length>0&&m.a.every(Number.isFinite),kind);
  const room=ROOMS.find(([,bx,bz,bw,bd])=>Math.abs(x-bx)<bw/2&&Math.abs(z-bz)<bd/2);assert.ok(room,kind);const [,bx,bz,bw,bd,bh]=room;
  for(let i=0;i<m.a.length;i+=9){const [px,py,pz]=m.a.slice(i,i+3);assert.ok(Math.abs(px-bx)<=bw/2-.39&&Math.abs(pz-bz)<=bd/2-.39&&py<=bh,`${kind} pokes into a wall`);}}
 assert.equal(FIREPLACES.length,1);const [fx,,fz]=FIREPLACES[0];assert.ok(Math.hypot(fx+15,fz+39.9)<.6,'fire inside the Stube fireplace');
});

test('walkable rooms keep their roof in a separate mesh, and the fallback renderers draw it in',async()=>{
 const {worldRoofs}=await import('../public/engine.js');
 const roofs=worldRoofs().filter(([b])=>b[7]==='room');assert.equal(roofs.length,2);
 // Icicles hang from the eaves outside the walls; nothing of the roof reaches below the eaves inside.
 for(const [[,x,z,w,d,h],g] of roofs){let top=0;for(let i=0;i<g.a.length;i+=9){const [px,py,pz]=g.a.slice(i,i+3);top=Math.max(top,py);
  assert.ok(py>=h-1,'roof parts end at the eaves (icicles included)');if(Math.abs(px-x)<w/2-.4&&Math.abs(pz-z)<d/2-.4)assert.ok(py>=h-.06,`roof hangs into the room (${py})`);}assert.ok(top>h+2);}
 const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
 assert.match(game,/renderer\.mode='WebGL-Kompatibilität';renderer\.upload\(withRoomRoofs\(\)\)/);
 assert.match(game,/renderer\.mode='Software';[^;]*;renderer\.upload\(withRoomRoofs\(\)\)/);
 const src=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
 assert.match(src,/this\.material\.maxSimultaneousLights=6/);assert.match(src,/l\.excludedMeshes\.push\(this\.snowfield\)/);
});

test('market stalls are wooden booths with a gable roof, decor and glow occluders inside their walls',async()=>{
 const {Mesh}=await import('../public/engine.js');
 const {marketStall,stallDecor,stallOccluders,STALL_ROOF,stallRoofY}=await import('../public/village.js');
 const {glowOccluders}=await import('../public/atmosphere.js');
 const stalls=WORLD.props.filter(p=>p[6]==='stall');assert.equal(stalls.length,6);
 const {eave,ridge,over,side,thick}=STALL_ROOF;
 for(const [x,z,w,d,h,c] of stalls){
  const m=new Mesh();marketStall(m,x,z,w,d,h,c);assert.ok(m.a.length>0&&m.a.every(Number.isFinite));
  let top=0;for(let i=0;i<m.a.length;i+=9){const [px,py,pz]=m.a.slice(i,i+3);top=Math.max(top,py);
   assert.ok(Math.abs(px-x)<=w/2+side+.03&&Math.abs(pz-z)<=d/2+over+.01,'booth stays under its roof');}
  assert.ok(Math.abs(top-(ridge+.08))<.01,`ridge at ${top}`);
  // The roof starts above head height; the open front keeps the counter (wares at y 1.31) visible.
  assert.ok(stallRoofY(d,d/2+over)===eave&&eave>=2.9);
  const wood=new Mesh(),snow=new Mesh(),lights=new Mesh();stallDecor(wood,snow,lights,x,z,w,d,h,'cocoa',['#ffffff']);
  for(const g of [wood,snow,lights])assert.ok(g.a.length>0&&g.a.every(Number.isFinite));
  // Occluders sit inside the walls, counter and roof: never in the open front or below the eaves outside.
  const o=new Mesh();stallOccluders(o,x,z,w,d,h);
  for(let i=0;i<o.a.length;i+=9){const [px,py,pz]=o.a.slice(i,i+3),dz=pz-z,roof=stallRoofY(d,dz);
   assert.ok(Math.abs(px-x)<=w/2+side&&Math.abs(dz)<=d/2+over,'occluder footprint');
   assert.ok(py<=roof-thick*.3+1e-6,'occluder below the roof surface');
   if(Math.abs(dz)>d/2)assert.ok(py>=roof-thick+1e-6,'outside the walls only within the roof slab');}
 }
 // Both glowing meshes carry the booth occluders.
 const all=glowOccluders(),one=new Mesh();stallOccluders(one,...stalls[0].slice(0,4),stalls[0][4]);
 assert.ok(all.a.length>=6*one.a.length);
 const src=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
 assert.match(src,/const festive=glowOccluders\(\);festive\.a=festive\.a\.concat\(vivid\(details\.lights\)\.a\)/);
 assert.match(src,/const occluded=glowOccluders\(\);occluded\.a=occluded\.a\.concat\(vivid\(bulbs,1\.7\)\.a\)/);
});

test('signposts: four posts with readable arrow boards above head height, off the paths',async()=>{
 const {Mesh}=await import('../public/engine.js');
 const {signBoards,signLabelQuads,signpost,SIGN_BOARD}=await import('../public/village.js');
 assert.equal(WORLD.signs.length,4);
 for(const [x,z,boards] of WORLD.signs){
  const prop=WORLD.props.find(p=>p[6]==='signpost'&&p[0]===x&&p[1]===z);assert.ok(prop,'collision prop under every signpost');
  assert.ok(!WORLD.paths.some(([px,pz,pw,pd])=>Math.abs(x-px)<pw/2+.4&&Math.abs(z-pz)<pd/2+.4),'post beside the path');
  assert.ok(boards.length>=3&&boards.length<=4);for(const [label,dx,dz] of boards){assert.ok(label.length>2&&label.length<=16,label);assert.ok(Math.hypot(dx,dz)>.9);}
 }
 const boards=signBoards(WORLD.signs);assert.equal(boards.length,WORLD.signs.reduce((n,s)=>n+s[2].length,0));
 const {top,gap,height,length}=SIGN_BOARD;
 for(const b of boards){assert.ok(b.y-height/2>=top-3*gap-height/2&&b.y-height/2>1.6,`board ${b.label} above the elves (${b.y})`);
  assert.ok(Math.abs(Math.hypot(b.ux,b.uz)-1)<1e-9);assert.ok(Math.abs(Math.hypot(b.x-b.post[0],b.z-b.post[1])-(length/2+.06))<1e-9);}
 // Two label quads per board, one on each face, in front of the face and facing away from it.
 const quads=signLabelQuads(boards);assert.equal(quads.length,2*boards.length);
 for(const q of quads){const b=boards[q.slot],[cx,,cz]=q.corners.reduce((s,p)=>s.map((v,i)=>v+p[i]/4),[0,0,0]);
  const off=(cx-b.x)*q.n[0]+(cz-b.z)*q.n[2];assert.ok(off>SIGN_BOARD.thick/2&&off<SIGN_BOARD.thick/2+.01,'label just in front of the face');}
 for(const [x,z] of WORLD.signs){const m=new Mesh();signpost(m,x,z,boards.filter(b=>b.post[0]===x&&b.post[1]===z));assert.ok(m.a.length>0&&m.a.every(Number.isFinite));}
 const src=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
 assert.match(src,/this\.signLabels=this\.signLabelMesh\(\)/);assert.match(src,/document\.fonts\.load\('600 64px Fredoka'\)\.then\(draw/);
});

test('startup: the saved quality reaches the Babylon renderer before the first upload',()=>{
 // Otherwise a start on 'low' sizes the canvas for 'medium' first and builds a medium shadow map
 // on upload that the next line drops again (extra GPU work while the page starts).
 const bab=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8'),game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
 assert.match(bab,/constructor\(canvas,quality='medium'\)\{/);assert.match(bab,/  this\.setQuality\(quality\);/);assert.doesNotMatch(bab,/this\.setQuality\('medium'\)/);
 assert.match(game,/renderer=new BabylonRenderer\(cv,quality\);renderer\.upload\(village\);/);
 assert.ok(game.indexOf("quality=localStorage.getItem('chaosQuality')")<game.indexOf('new BabylonRenderer(cv,quality)'),'read before the renderer starts');
});

test('compact snapshots: the browser keeps name and look and fills the 0 placeholders back in',async()=>{
 const {restoreRoster,ROSTER_FIELDS}=await import('../public/wire.js');
 assert.deepEqual([...ROSTER_FIELDS],[1,2,11,12,20]);
 const full=(id,name)=>{const r=Array(31).fill(0);r[0]=id;r[1]=name;r[2]='#d44e47';r[11]='santa';r[12]='#f5c6a1';r[20]='classic';r[3]=1;return r;};
 const lean=id=>{const r=full(id,0);for(const i of ROSTER_FIELDS)r[i]=0;r[3]=2;return r;};
 const cache=new Map();restoreRoster([full('a','Anna'),full('b','Bert')],cache);
 const rows=restoreRoster([lean('a'),lean('b'),lean('c')],cache);
 assert.deepEqual(rows[0].filter((_,i)=>ROSTER_FIELDS.includes(i)),['Anna','#d44e47','santa','#f5c6a1','classic']);assert.equal(rows[0][3],2,'live fields untouched');
 assert.equal(rows[2][1],'Wichtel','unknown players get a neutral name until the next full roster');assert.equal(rows[2][2],undefined);
 const changed=full('a','Anna');changed[20]='party';restoreRoster([changed],cache);assert.equal(restoreRoster([lean('a')],cache)[0][20],'party');
 assert.equal(restoreRoster(undefined,cache),undefined);
 const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
 assert.match(game,/if\(m\.t==='state'\)\{restoreRoster\(m\.p,roster\);/);assert.match(game,/m\.t==='welcome'\)\{roster\.clear\(\);/);
});
